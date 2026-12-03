"""Read-only view of everything the video DB holds for one Betfair event."""
from db import connect, print_rows
from validation import validate_mapping


def prompt_event_id():
    event_id = input("EVENT_ID (Betfair event): ").strip()
    if not event_id:
        raise SystemExit("EVENT_ID is required")
    print("-" * 47)
    return event_id


def show_event(event_id):
    with connect() as conn, conn.cursor() as cur:
        print("\nTBL_SPORT_EVENT")
        cur.execute("select * from tbl_sport_event where event_id = %s", (event_id,))
        print_rows(cur)

        print("TBL_MAPPED_ENTITIES")
        cur.execute("""
            select video_item_id, mapping_provider_id, mapping_secondary_id, mapping_status_id,
                   approval_status_id, matching_type_id, modified_by_user, modified_date
            from tbl_mapped_entities where mapping_primary_id = %s
            order by video_item_id
        """, (event_id,))
        print_rows(cur)

        print("TBL_SCHEDULE_ITEM (items mapped to the event)")
        cur.execute("""
            select si.video_item_id, si.provider_id, si.provider_event_id, si.provider_event_name,
                   si.channel_id, si.channel_sub_cat_id, si.brand_id, si.stream_type_id,
                   si.import_status_id, si.approval_status_id,
                   si.override_starttime_gmt, si.override_endtime_gmt, si.lead_time_sec, si.trail_time_sec
            from tbl_schedule_item si
            where si.video_item_id in (select video_item_id from tbl_mapped_entities where mapping_primary_id = %s)
            order by si.video_item_id
        """, (event_id,))
        print_rows(cur)

        print("TBL_STREAM_STATE")
        cur.execute("""
            select * from tbl_stream_state
            where video_item_id in (select video_item_id from tbl_mapped_entities where mapping_primary_id = %s)
            order by video_item_id
        """, (event_id,))
        print_rows(cur)

        print(f"Export check for event {event_id} (schedule items VHS will export for it):")
        found = validate_mapping(cur, event_id)
        print(f"\n-- {found} row(s): " + ("VHS will export this mapping on its next run" if found
                                           else "VHS will NOT export this mapping"))
        conn.rollback()
