"""Map a Betfair event to a provider stream on Web and Mobile (FanDuel brand) in the video DB.

For each channel it finds the provider's schedule item (or creates one), opens its stream
window for today, maps it to the Betfair event with an approved mapping, and sets the
stream state to STREAM/OPEN. It then runs the VHS export check for the event.
Everything happens in one transaction, and nothing is committed until you confirm.
"""
from brand import Brand
from channel import Channel
from channel_sub_cat import ChannelSubCat
from db import connect
from providers import Provider
from validation import validate_mapping

BRAND_ID = Brand.FANDUEL.value
CHANNELS = [
    ("Web", Channel.WEB.value, ChannelSubCat.WEB.value),
    ("Mobile", Channel.MOBILE.value, ChannelSubCat.ANDROID_AND_IOS.value),
]
# Providers whose schedule items are visualisations (VIZ) rather than video (VID).
VIZ_PROVIDER_IDS = {32, 34, 39, 41}
MODIFIED_BY_SYSTEM_ID = 5  # DBA
MODIFIED_BY_USER = "live-video-queries"
# Start of the stream window: an hour ago, but never before today (UTC), so the
# item stays inside the VHS export window for today.
STREAM_START = "greatest((now() at time zone 'UTC') - interval '1 hour', (now() at time zone 'UTC')::date)"


def prompt_inputs():
    event_id = input("EVENT_ID (Betfair event): ").strip()
    provider_event_id = input("PROVIDER_EVENT_ID: ").strip()
    provider_id = int(input("PROVIDER_ID (e.g. 33 BetRadar V2, 40 Genius): ").strip())
    if not event_id or not provider_event_id:
        raise SystemExit("EVENT_ID and PROVIDER_EVENT_ID are required")
    print("-" * 47)
    return event_id, provider_event_id, provider_id


def map_event(event_id, provider_event_id, provider_id, dry_run=False):
    with connect() as conn, conn.cursor() as cur:
        check_provider(cur, provider_id)
        event_name, sport_id = ensure_sport_event(cur, event_id)
        sibling = find_sibling_item(cur, provider_id, provider_event_id)

        for label, channel_id, sub_cat_id in CHANNELS:
            print()
            video_item_id = upsert_schedule_item(cur, label, provider_id, provider_event_id, channel_id, sub_cat_id,
                                                 event_name, sport_id, sibling)
            upsert_mapping(cur, video_item_id, event_id, event_name)
            set_stream_state(cur, video_item_id)

        print(f"\nExport check for event {event_id} (schedule items VHS will export for it):")
        found = validate_mapping(cur, event_id)
        print(f"\n-- {found} row(s): " + ("VHS will export this mapping on its next run" if found
                                           else "VHS will NOT export this mapping"))

        if dry_run:
            conn.rollback()
            print("\nDry run: rolled back, nothing was saved.")
        elif input("\nCommit these changes? [y/N] ").strip().lower() == "y":
            conn.commit()
            print("Committed.")
        else:
            conn.rollback()
            print("Rolled back, nothing was saved.")


def check_provider(cur, provider_id):
    cur.execute("select provider_description from tbl_type_provider where provider_id = %s", (provider_id,))
    row = cur.fetchone()
    if not row:
        raise SystemExit(f"Unknown PROVIDER_ID {provider_id}")
    print(f"Provider {provider_id}: {row[0]}")


def ensure_sport_event(cur, event_id):
    """Return (name, sport id) of the Betfair event, adding it if it isn't in TBL_SPORT_EVENT."""
    cur.execute("select name, event_type_id from tbl_sport_event where event_id = %s", (event_id,))
    row = cur.fetchone()
    if row:
        print(f"Event {event_id}: {row[0]} (sport {row[1]})")
        return row[0], int(row[1])

    print(f"Event {event_id} is not in TBL_SPORT_EVENT. It will be added, but the catalogue sync "
          "deletes events that aren't in the Betfair catalogue.")
    name = input("Event name: ").strip()
    sport_id = int(input("Betfair sport id (e.g. 1 Football, 2 Tennis, 7522 Basketball): ").strip())
    cur.execute("""
        insert into tbl_sport_event (event_id, name, event_type_id, open_date, competition_name,
                                     data_for_mapping_updated_at, in_play)
        values (%s, %s, %s, (now() at time zone 'UTC') - interval '1 hour', %s, now() at time zone 'UTC', 'Y')
    """, (event_id, name, str(sport_id), name))
    print(f"   added event {event_id}")
    return name, sport_id


def find_sibling_item(cur, provider_id, provider_event_id):
    """Any existing item for this provider event (any channel or brand), to copy provider details from."""
    cur.execute("""
        select provider_event_name, provider_sports_type, stream_type_id
        from tbl_schedule_item
        where provider_id = %s and provider_event_id = %s
        order by (brand_id = %s) desc, modified_date desc
        limit 1
    """, (provider_id, provider_event_id, BRAND_ID))
    return cur.fetchone()


def upsert_schedule_item(cur, label, provider_id, provider_event_id, channel_id, sub_cat_id,
                         event_name, sport_id, sibling):
    stream_type_id = sibling[2] if sibling else (2 if provider_id in VIZ_PROVIDER_IDS else 1)
    cur.execute("""
        select video_item_id from tbl_schedule_item
        where provider_id = %s and provider_event_id = %s and channel_id = %s and brand_id = %s
          and stream_type_id = %s
        order by modified_date desc
        limit 1
    """, (provider_id, provider_event_id, channel_id, BRAND_ID, stream_type_id))
    row = cur.fetchone()

    if row:
        video_item_id = row[0]
        cur.execute(f"""
            update tbl_schedule_item
            set provider_starttime_gmt = {STREAM_START},
                provider_endtime_gmt = null,
                override_starttime_gmt = {STREAM_START},
                override_endtime_gmt = null,
                import_status_id = case when import_status_id in ('N', 'U') then import_status_id else 'N' end,
                approval_status_id = 'A',
                modified_by_system_id = %s,
                modified_by_user = %s,
                modified_date = now() at time zone 'UTC'
            where video_item_id = %s
        """, (MODIFIED_BY_SYSTEM_ID, MODIFIED_BY_USER, video_item_id))
        print(f"{label}: updated schedule item {video_item_id}")
        return video_item_id

    provider_event_name = sibling[0] if sibling else event_name
    provider_sports_type = sibling[1] if sibling else None
    cur.execute(f"""
        insert into tbl_schedule_item
            (video_item_id, provider_id, provider_event_id, provider_event_name, provider_sports_type,
             provider_starttime_gmt, override_starttime_gmt, betfair_sports_id, lead_time_sec, trail_time_sec,
             channel_id, channel_sub_cat_id, import_status_id, approval_status_id, review_status_yn,
             modified_by_system_id, modified_by_user, modified_date, stream_type_id, created_date, brand_id)
        values
            (nextval('video_item_id_seq'), %s, %s, %s, %s,
             {STREAM_START}, {STREAM_START}, %s, 300, 0,
             %s, %s, 'N', 'A', 'N',
             %s, %s, now() at time zone 'UTC', %s, now() at time zone 'UTC', %s)
        returning video_item_id
    """, (provider_id, provider_event_id, provider_event_name, provider_sports_type, sport_id,
          channel_id, sub_cat_id, MODIFIED_BY_SYSTEM_ID, MODIFIED_BY_USER, stream_type_id, BRAND_ID))
    video_item_id = cur.fetchone()[0]
    print(f"{label}: added schedule item {video_item_id}")
    return video_item_id


def upsert_mapping(cur, video_item_id, event_id, event_name):
    """Approved mapping from the video item to the Betfair event (mapping provider is always Betfair)."""
    cur.execute(f"""
        insert into tbl_mapped_entities
            (video_item_id, mapping_provider_id, mapping_primary_id, mapping_secondary_id, mapping_description,
             mapping_status_id, approval_status_id, modified_by_system_id, modified_by_user, modified_date,
             matching_type_id, facet_start_time, created_date)
        values (%s, %s, %s, %s, %s, 'N', 'A', %s, %s, now() at time zone 'UTC', 'M', {STREAM_START},
                now() at time zone 'UTC')
        on conflict (video_item_id, mapping_provider_id, mapping_primary_id, mapping_secondary_id) do update
        set mapping_status_id = 'N',
            approval_status_id = 'A',
            modified_by_system_id = excluded.modified_by_system_id,
            modified_by_user = excluded.modified_by_user,
            modified_date = excluded.modified_date
    """, (video_item_id, Provider.BETFAIR.value, event_id, f"EVENT:{event_id}", event_name[:100],
          MODIFIED_BY_SYSTEM_ID, MODIFIED_BY_USER))
    print(f"   mapped {video_item_id} -> event {event_id}")


def set_stream_state(cur, video_item_id):
    cur.execute("delete from tbl_stream_state where video_item_id = %s and stream_state <> 'STREAM'",
                (video_item_id,))
    cur.execute("""
        insert into tbl_stream_state (video_item_id, stream_state, facet_state)
        values (%s, 'STREAM', 'OPEN')
        on conflict (video_item_id, stream_state) do update set facet_state = 'OPEN'
    """, (video_item_id,))
    print(f"   stream state {video_item_id} -> STREAM/OPEN")
