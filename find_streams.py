"""List a provider's FanDuel streams that start from 30 minutes ago up to 1 day ahead (read-only).

Use it to pick a PROVIDER_EVENT_ID to map to a Betfair event with `python main.py update`.
"""
from brand import Brand
from db import connect

BRAND_ID = Brand.FANDUEL.value
WINDOW_BEFORE = "30 minutes"
WINDOW_AFTER = "1 day"
TABLE_FORMAT = "   {:<15} {:<17} {:<18} {:<40} {:<30} {:<12} {}"


def prompt_provider_id():
    provider_id = input("PROVIDER_ID (e.g. 33 BetRadar V2, 40 Genius): ").strip()
    if not provider_id.isdigit():
        raise SystemExit("PROVIDER_ID must be a number")
    print("-" * 47)
    return int(provider_id)


def find_streams(provider_id):
    with connect() as conn, conn.cursor() as cur:
        cur.execute("select provider_description from tbl_type_provider where provider_id = %s", (provider_id,))
        row = cur.fetchone()
        if not row:
            raise SystemExit(f"Unknown PROVIDER_ID {provider_id}")

        # One line per provider event: its items for each channel are grouped together.
        # Start is the override start when set, otherwise the provider start (same as VRA).
        cur.execute(f"""
            select si.provider_event_id,
                   min(coalesce(si.override_starttime_gmt, si.provider_starttime_gmt)) as start_time,
                   max(ts.sports_description) as sport,
                   max(coalesce(si.override_event_name, si.provider_event_name)) as event_name,
                   max(coalesce(si.override_competition, si.provider_competition)) as competition,
                   string_agg(distinct case si.channel_id when 1 then 'Web' when 2 then 'Mobile'
                                       else si.channel_id::text end, ', ') as channels,
                   string_agg(distinct me.mapping_primary_id, ', ') as mapped_to
            from tbl_schedule_item si
            left join tbl_type_sports ts on ts.sports_id = si.betfair_sports_id
            left join tbl_mapped_entities me
                   on me.video_item_id = si.video_item_id
                  and me.mapping_provider_id = 7
                  and me.mapping_status_id in ('N', 'U', 'O')
                  and me.approval_status_id = 'A'
            where si.provider_id = %s
              and si.brand_id = %s
              and si.import_status_id not in ('D', 'I')
              and coalesce(si.override_starttime_gmt, si.provider_starttime_gmt)
                  between (now() at time zone 'UTC') - interval '{WINDOW_BEFORE}'
                      and (now() at time zone 'UTC') + interval '{WINDOW_AFTER}'
            group by si.provider_event_id
            order by start_time, si.provider_event_id
        """, (provider_id, BRAND_ID))
        rows = cur.fetchall()
        conn.rollback()

    print(f"Provider {provider_id}: {row[0]}")
    print(f"FanDuel streams starting from {WINDOW_BEFORE} ago to {WINDOW_AFTER} ahead (UTC):\n")
    if not rows:
        print("-- no streams found")
        return

    print(TABLE_FORMAT.format("Provider event", "Start (UTC)", "Sport", "Event", "Competition", "Channels",
                              "Mapped to Betfair event"))
    for provider_event_id, start, sport, name, competition, channels, mapped_to in rows:
        print(TABLE_FORMAT.format(
            provider_event_id,
            start.strftime("%Y-%m-%d %H:%M"),
            short(sport, 18),
            short(name, 40),
            short(competition, 30),
            channels,
            mapped_to or "-",
        ))
    print(f"\n-- {len(rows)} stream(s)")


def short(text, width):
    text = text or "-"
    return text if len(text) <= width else text[:width - 1] + "…"
