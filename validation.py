# Same filters the VHS exporter uses for "events with live video": if this returns
# at least one row for the event, VHS will export the mapping on its next run.
# Takes one parameter: a LIKE pattern for MAPPING_PRIMARY_ID, e.g. '%38463334%'.
QUERY_VALIDATE_MAPPING = """
select
    tsi.OVERRIDE_STARTTIME_GMT,
    tsi.VIDEO_ITEM_ID as VIDEO_IT1_10_2_,
    tsi.APPROVAL_STATUS_ID as APPROVAL2_10_2_,
    tsi.MODIFIED_BY_IP as MODIFIED3_10_2_,
    tsi.MODIFIED_BY_SYSTEM_ID as MODIFIED4_10_2_,
    tsi.MODIFIED_BY_USER as MODIFIED5_10_2_,
    tsi.MODIFIED_DATE as MODIFIED6_10_2_,
    tsi.BETFAIR_SPORTS_ID as BETFAIR_7_10_2_,
    tsi.BRAND_ID as BRAND_ID8_10_2_,
    tsi.CREATED_DATE as CREATED_9_10_2_,
    tsi.IMPORT_STATUS_ID as IMPORT_10_10_2_,
    tsi.EXTRACTED_FROM_MULTI_MATCH as EXTRACT11_10_2_,
    tsi.LEAD_TIME_SEC as LEAD_TI12_10_2_,
    tsi.OVERRIDE_BLOCKED_COUNTRIES as OVERRID13_10_2_,
    tsi.OVERRIDE_COMPETITION as OVERRID14_10_2_,
    tsi.OVERRIDE_COUNTRY as OVERRID15_10_2_,
    tsi.OVERRIDE_ENDTIME_GMT as OVERRID16_10_2_,
    tsi.OVERRIDE_EVENT_NAME as OVERRID17_10_2_,
    tsi.OVERRIDE_STARTTIME_GMT as OVERRID18_10_2_,
    tsi.OVERRIDE_VENUE as OVERRID19_10_2_,
    tsi.PROVIDER_CHARGEABLE_FLAG as PROVIDE20_10_2_,
    tsi.PROVIDER_BLOCKED_COUNTRIES as PROVIDE21_10_2_,
    tsi.PROVIDER_COMPETITION as PROVIDE22_10_2_,
    tsi.PROVIDER_COUNTRY as PROVIDE23_10_2_,
    tsi.PROVIDER_ENDTIME_GMT as PROVIDE24_10_2_,
    tsi.PROVIDER_EVENT_NAME as PROVIDE25_10_2_,
    tsi.PROVIDER_STARTTIME_GMT as PROVIDE26_10_2_,
    tsi.PROVIDER_VENUE as PROVIDE27_10_2_,
    tsi.PROVIDER_EVENT_ID as PROVIDE28_10_2_,
    tsi.PROVIDER_FINISHED as PROVIDE29_10_2_,
    tsi.PROVIDER_ID as PROVIDE30_10_2_,
    tsi.PROVIDER_LANGUAGES as PROVIDE31_10_2_,
    tsi.PROVIDER_SPORTS_TYPE as PROVIDE32_10_2_,
    tsi.PROVIDER_STREAMING_URL as PROVIDE33_10_2_,
    tsi.REVIEW_STATUS_YN as REVIEW_34_10_2_,
    tsi.STREAM_TYPE_ID as STREAM_35_10_2_,
    tsi.TRAIL_TIME_SEC as TRAIL_T36_10_2_,
    tsi.CHANNEL_SUB_CAT_ID as CHANNEL37_10_2_,
    tsi.CHANNEL_ID as CHANNEL38_10_2_,
    me.VIDEO_ITEM_ID as VIDEO_IT4_10_4_,
    me.MAPPING_PRIMARY_ID as MAPPING_1_5_4_,
    me.MAPPING_PROVIDER_ID as MAPPING_2_5_4_,
    me.MAPPING_SECONDARY_ID as MAPPING_3_5_4_,
    me.VIDEO_ITEM_ID as VIDEO_IT4_5_4_,
    me.MAPPING_PRIMARY_ID as MAPPING_1_5_0_,
    me.MAPPING_PROVIDER_ID as MAPPING_2_5_0_,
    me.MAPPING_SECONDARY_ID as MAPPING_3_5_0_,
    me.VIDEO_ITEM_ID as VIDEO_IT4_5_0_,
    me.APPROVAL_STATUS_ID as APPROVAL5_5_0_,
    me.MODIFIED_BY_IP as MODIFIED6_5_0_,
    me.MODIFIED_BY_SYSTEM_ID as MODIFIED7_5_0_,
    me.MODIFIED_BY_USER as MODIFIED8_5_0_,
    me.MODIFIED_DATE as MODIFIED9_5_0_,
    me.CREATED_DATE as CREATED10_5_0_,
    me.INEXACT_EDIT_DIST_LOGIC_SCORE as INEXACT11_5_0_,
    me.EXCH_RACE_ID as EXCH_RA12_5_0_,
    me.FACET_START_TIME as FACET_S13_5_0_,
    me.INEXACT_MANUALLY_APPROVED as INEXACT14_5_0_,
    me.MAPPING_DESCRIPTION as MAPPING15_5_0_,
    me.MAPPING_STATUS_ID as MAPPING16_5_0_,
    me.MATCHING_TYPE_ID as MATCHIN17_5_0_,
    me.MEETING_NAME as MEETING18_5_0_,
    me.RAMP_ID as RAMP_ID19_5_0_,
    me.INEXACT_SPEC_LOGIC_SCORE as INEXACT20_5_0_,
    me.INEXACT_TOTAL_SCORE as INEXACT21_5_0_,
    me.INEXACT_USED_MATCHERS as INEXACT22_5_0_,
    me.VENUE_NAME as VENUE_N23_5_0_,
    me.RACE_WIN_MARKET_NAME as RACE_WI24_5_0_,
    scheduleit4_.VIDEO_ITEM_ID as VIDEO_IT1_10_5_,
    scheduleit4_.VIDEO_ITEM_ID as VIDEO_IT1_4_5_,
    scheduleit4_.LOCALE as LOCALE2_4_5_,
    scheduleit4_.VIDEO_ITEM_ID as VIDEO_IT1_4_1_,
    scheduleit4_.LOCALE as LOCALE2_4_1_,
    scheduleit4_.MODIFIED_BY_IP as MODIFIED3_4_1_,
    scheduleit4_.MODIFIED_BY_SYSTEM_ID as MODIFIED4_4_1_,
    scheduleit4_.MODIFIED_BY_USER as MODIFIED5_4_1_,
    scheduleit4_.MODIFIED_DATE as MODIFIED6_4_1_,
    scheduleit4_.LOCALIZED_EVENT_NAME as LOCALIZE7_4_1_
from TBL_SCHEDULE_ITEM tsi
         left outer join TBL_MAPPED_ENTITIES me on tsi.VIDEO_ITEM_ID=me.VIDEO_ITEM_ID
         left outer join TBL_LOCALISED_EVENT_NAME scheduleit4_ on tsi.VIDEO_ITEM_ID=scheduleit4_.VIDEO_ITEM_ID
where 1=1
  and (
    tsi.OVERRIDE_STARTTIME_GMT <= (now() at time zone 'UTC')::date + time '23:59:59' and
    (
        (tsi.OVERRIDE_ENDTIME_GMT is null and tsi.OVERRIDE_STARTTIME_GMT >= (now() at time zone 'UTC')::date + time '00:00:00')
            or tsi.OVERRIDE_ENDTIME_GMT >= (now() at time zone 'UTC')::date - 1 + time '23:59:59'
        )
    )
  and tsi.BRAND_ID in (3)
  and tsi.IMPORT_STATUS_ID in ('N', 'U', 'O')
  and me.MAPPING_STATUS_ID in ('N', 'U', 'O')
  and me.APPROVAL_STATUS_ID in ('A')
  and me.mapping_primary_id LIKE %s
"""


CHANNEL_NAMES = {1: "Web", 2: "Mobile", 3: "Archive"}
MAPPING_STATUS_NAMES = {"N": "new", "U": "updated", "O": "overridden"}
TABLE_FORMAT = "   {:<11} {:<8} {:<9} {:<15} {:<28} {:<16} {}"


def validate_mapping(cur, event_id):
    """Run the export check for an event; print a table of the rows found and return the row count."""
    cur.execute(QUERY_VALIDATE_MAPPING, (f"%{event_id}%",))
    columns = [c.name for c in cur.description]
    rows = [dict(zip(columns, row)) for row in cur.fetchall()]
    if not rows:
        return 0

    print(TABLE_FORMAT.format("Video item", "Channel", "Provider", "Provider event", "Mapped to", "Mapping",
                              "Stream start (UTC)"))
    for row in rows:
        mapping_provider = int(row["mapping_2_5_0_"])
        mapped_to = (f"Betfair event {row['mapping_1_5_0_']}" if mapping_provider == 7
                     else f"provider {mapping_provider} (VRA ignores)")
        mapping = f"{MAPPING_STATUS_NAMES.get(row['mapping16_5_0_'], row['mapping16_5_0_'])}, approved"
        print(TABLE_FORMAT.format(
            row["video_it1_10_2_"],
            CHANNEL_NAMES.get(int(row["channel38_10_2_"]), row["channel38_10_2_"]),
            row["provide30_10_2_"],
            row["provide28_10_2_"],
            mapped_to,
            mapping,
            row["override_starttime_gmt"].strftime("%Y-%m-%d %H:%M"),
        ))
    return len(rows)
