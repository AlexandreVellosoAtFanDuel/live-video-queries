"""List Betfair events starting from 30 minutes ago to 1 day ahead, with the providers whose
video and visualisation streams are mapped to each one on FanDuel (read-only).

Same list as the admin console's mapping page, plus which provider each mapping comes from.
"""
from collections import defaultdict

from brand import Brand
from db import connect
from find_streams import WINDOW_AFTER, WINDOW_BEFORE, short

BRAND_ID = Brand.FANDUEL.value
VIDEO_STREAM_TYPES = {1, 3}  # VID, PRE_VID
VIZ_STREAM_TYPES = {2}       # VIZ
CHANNEL_NAMES = {1: "Web", 2: "Mobile"}
TABLE_FORMAT = "   {:<14} {:<26} {:<36} {:<10} {:<17} {:<30} {}"


def prompt_filters():
    name = input("Event name contains (blank for all): ").strip()
    show = input("Show [a]ll, [m]apped or [u]nmapped events (default all): ").strip().lower()[:1] or "a"
    if show not in ("a", "m", "u"):
        raise SystemExit("Choose a, m or u")
    print("-" * 47)
    return name, show


def find_events(name_filter="", show="a"):
    with connect() as conn, conn.cursor() as cur:
        cur.execute(f"""
            select se.event_id, se.open_date, ts.sports_description, se.competition_name, se.name,
                   si.stream_type_id, si.provider_id, tp.provider_description, si.channel_id
            from tbl_sport_event se
            left join tbl_type_sports ts on ts.sports_id::text = se.event_type_id::text
            left join tbl_mapped_entities me
                   on me.mapping_primary_id = se.event_id
                  and me.mapping_provider_id = 7
                  and me.mapping_status_id in ('N', 'U', 'O')
                  and me.approval_status_id = 'A'
            left join tbl_schedule_item si
                   on si.video_item_id = me.video_item_id
                  and si.brand_id = %s
                  and si.import_status_id not in ('D', 'I')
            left join tbl_type_provider tp on tp.provider_id = si.provider_id
            where se.open_date between (now() at time zone 'UTC') - interval '{WINDOW_BEFORE}'
                                   and (now() at time zone 'UTC') + interval '{WINDOW_AFTER}'
              and se.name ilike %s
            order by se.open_date, se.event_id
        """, (BRAND_ID, f"%{name_filter}%"))
        rows = cur.fetchall()
        conn.rollback()

    events = group_by_event(rows)
    if show == "m":
        events = [e for e in events if e["video"] or e["viz"]]
    elif show == "u":
        events = [e for e in events if not e["video"] and not e["viz"]]

    print(f"Betfair events starting from {WINDOW_BEFORE} ago to {WINDOW_AFTER} ahead (UTC), "
          "with the providers mapped on FanDuel:\n")
    if not events:
        print("-- no events found")
        return

    print(TABLE_FORMAT.format("Sport", "Competition", "Event", "Event ID", "Start (UTC)", "Video providers",
                              "Viz providers"))
    for e in events:
        print(TABLE_FORMAT.format(
            short(e["sport"], 14),
            short(e["competition"], 26),
            short(e["name"], 36),
            e["event_id"],
            e["start"].strftime("%Y-%m-%d %H:%M") if e["start"] else "-",
            short(describe_providers(e["video"]), 30),
            describe_providers(e["viz"]),
        ))
    mapped = sum(1 for e in events if e["video"] or e["viz"])
    print(f"\n-- {len(events)} event(s), {mapped} with at least one mapped stream")


def group_by_event(rows):
    """One dict per event; video/viz map (provider id, name) -> set of channels."""
    events = {}
    for event_id, start, sport, competition, name, stream_type, provider_id, provider_name, channel_id in rows:
        event = events.setdefault(event_id, {
            "event_id": event_id, "start": start, "sport": sport, "competition": competition, "name": name,
            "video": defaultdict(set), "viz": defaultdict(set),
        })
        if provider_id is None:
            continue
        kind = "video" if stream_type in VIDEO_STREAM_TYPES else "viz" if stream_type in VIZ_STREAM_TYPES else None
        if kind:
            event[kind][(provider_id, provider_name)].add(CHANNEL_NAMES.get(channel_id, str(channel_id)))
    return list(events.values())


def describe_providers(providers):
    """'33 Betradar v2' per provider; adds the channel when only Web or only Mobile is mapped."""
    if not providers:
        return "-"
    parts = []
    for (provider_id, provider_name), channels in sorted(providers.items()):
        text = f"{provider_id} {provider_name}"
        if channels != {"Web", "Mobile"}:
            text += f" ({', '.join(sorted(channels))} only)"
        parts.append(text)
    return ", ".join(parts)
