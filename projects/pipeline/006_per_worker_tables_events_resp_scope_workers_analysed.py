# Cell 6: Per-worker tables: EVENTS, RESP_SCOPE, WORKERS_ANALYSED
# type CODE, cellId 3de75988-fd1c-4e45-91c8-6ec73829f0bb

if WI_IDLE:
    print('idle run (no pending request): cell skipped')
else:
    wi_dc.query('CREATE SCHEMA IF NOT EXISTS HEX_DATA.__WORKER_INVESTIGATION')
    # Per-worker tables RESP_SCOPE, SET_ASIDE, RESP_ORIGIN, EVENTS (rebuilt for WORKER_EUIDS only; other workers' rows are kept) and WORKERS_ANALYSED.
    # Scope (method): delivered work = statuses 2/5/7, rejected = 9 (kept to read the rejection); WINDOW_DAYS days on COMPLETED_AT (not created_at);
    # SET ASIDE from every count: platform copies, delivery copies, synthetic re-imports, admin-phase copies and delivered rows with no completion time (port of the skill's
    # select_scope.classify_set_aside; its "template answers 404" evidence needs the admin API and is not available here, tags are);
    # also set aside (Ruben, 2026-12-04): rows that are not the worker's own session on the platform. 'api_submissions' are responses submitted or canceled through the API
    # (callback projects: the worker works and reports time on a front-facing project, never on these); 'no_session_rows' have no time spent and no session data whatever
    # their status reason (QC copies that were later rejected by hand, for one). Checked on 20 analyzed workers: every row submitted by a worker has time spent;
    # one row per TASK_ID (version chains collapse to the delivered version; ROOT_RESPONSE_ID is the worker's own root version); the event log is read from
    # the delivered version, or from the root when only the root carries it. Scans are bounded by CREATED_AT (SCAN_BOUND_DAYS).
    assert SCAN_BOUND_DAYS >= WINDOW_DAYS
    WI_SCOPE_CTE = """
WITH RECURSIVE u AS (
  SELECT ID AS USER_ID, EUID FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.USERS WHERE UPPER(EUID) IN (__EUIDS__)
),
cand AS (
  SELECT tr.ID AS TASK_RESPONSE_ID, tr.TASK_ID, tr.PROJECT_ID, p.NAME AS PROJECT_NAME, tr.USER_ID, u.EUID, tr.STATUS,
    tr.CREATED_AT AS RESPONSE_CREATED_AT, tr.COMPLETED_AT AS RESPONSE_COMPLETED_AT, tr.EDIT_OF_ID, tr.COPIED_FROM_ID,
    NULLIF(TRIM(tr.STATUS_CHANGE_REASON), '') AS SCR, COALESCE(tr.TIME_SPENT_IN_SECS, 0) AS TSECS,
    COALESCE(TRY_TO_DOUBLE(TO_VARCHAR(tr.METADATA:taskResponseTime)), 0) AS TRACKED_S, COALESCE(TRY_TO_DOUBLE(TO_VARCHAR(tr.METADATA:keyPresses)), 0) AS KEYS_N,
    (tr.METADATA:userEventLog IS NOT NULL) AS HAS_EVENT_LOG_KEY,
    COALESCE(ARRAY_SIZE(TRY_PARSE_JSON(TO_VARCHAR(tr.METADATA:userEventLog))), 0) AS LOG_EVENTS
  FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASK_RESPONSES tr
  JOIN u ON u.USER_ID = tr.USER_ID
  LEFT JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.PROJECTS p ON p.ID = tr.PROJECT_ID
  WHERE tr.CREATED_AT >= DATEADD('day', -__SCAN_DAYS__, CURRENT_TIMESTAMP()) AND tr.CREATED_AT < __END__
    AND tr.STATUS IN (__STATUSES__)
    AND ((tr.COMPLETED_AT >= DATEADD('day', -__WINDOW_DAYS__, CURRENT_TIMESTAMP()) AND tr.COMPLETED_AT < __END__) OR tr.COMPLETED_AT IS NULL)
),
tg AS (
  SELECT pt.PROJECT_ID, ARRAY_AGG(DISTINCT LOWER(t.NAME)) AS TAGS
  FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.PROJECT_TAGS pt JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TAGS t ON t.ID = pt.TAG_ID
  WHERE pt.PROJECT_ID IN (SELECT DISTINCT PROJECT_ID FROM cand) AND NOT COALESCE(pt._FIVETRAN_DELETED, FALSE) AND NOT COALESCE(t._FIVETRAN_DELETED, FALSE)
  GROUP BY 1
),
c2 AS (
  SELECT c.*, COALESCE(tg.TAGS, ARRAY_CONSTRUCT()) AS TAGS,
    DATEDIFF('millisecond', c.RESPONSE_CREATED_AT, c.RESPONSE_COMPLETED_AT) / 1000.0 AS DWELL_S,
    (c.COPIED_FROM_ID IS NULL AND (c.SCR IS NULL OR LOWER(c.SCR) = 'overwritten by a synthetic upload') AND c.TRACKED_S = 0 AND c.KEYS_N = 0 AND c.LOG_EVENTS = 0) AS SESSIONLESS
  FROM cand c LEFT JOIN tg ON tg.PROJECT_ID = c.PROJECT_ID
),
c3 AS (
  SELECT c2.*,
    ARRAYS_OVERLAP(c2.TAGS, ARRAY_CONSTRUCT('delivery copy', 'copied for delivery', 'delivered')) AS TAG_DELIVERY,
    ARRAYS_OVERLAP(c2.TAGS, ARRAY_CONSTRUCT('delivery copy', 'copied for delivery', 'delivered', 'copied with responses', 'copy for delivery')) AS TAG_COPY
  FROM c2
),
c4 AS (
  SELECT c3.*,
    CASE
      WHEN c3.COPIED_FROM_ID IS NOT NULL THEN 'platform_copy'
      WHEN LOWER(COALESCE(c3.SCR, '')) LIKE '%via api%' OR LOWER(COALESCE(c3.SCR, '')) LIKE '%external api%' THEN 'api_submissions'
      WHEN NOT c3.SESSIONLESS AND c3.TSECS = 0 AND c3.TRACKED_S = 0 AND c3.KEYS_N = 0 AND c3.LOG_EVENTS = 0 AND c3.RESPONSE_COMPLETED_AT IS NOT NULL THEN 'no_session_rows'
      WHEN NOT c3.SESSIONLESS THEN NULL
      WHEN LOWER(COALESCE(c3.PROJECT_NAME, '')) LIKE '[synthetic]%' AND c3.TSECS = 0 THEN 'synthetic_reimports'
      WHEN c3.DWELL_S < -60 THEN 'synthetic_reimports'
      WHEN c3.TSECS = 0 AND ((c3.DWELL_S BETWEEN 0 AND 30) OR c3.TAG_DELIVERY) THEN 'delivery_copies'
      WHEN c3.RESPONSE_COMPLETED_AT IS NULL THEN IFF(c3.STATUS IN (__DELIVERED__) AND (c3.TSECS = 0 OR c3.TAG_COPY), 'no_completion_timestamp', NULL)
      WHEN c3.TSECS > 0 AND ((c3.DWELL_S IS NOT NULL AND c3.TSECS > c3.DWELL_S + 60) OR c3.TAG_COPY) THEN 'admin_phase_copies'
      ELSE NULL
    END AS SET_ASIDE_CLASS
  FROM c3
),
c5 AS (
  SELECT c4.*, COALESCE(c4.RESPONSE_COMPLETED_AT >= DATEADD('day', -__WINDOW_DAYS__, CURRENT_TIMESTAMP()) AND c4.RESPONSE_COMPLETED_AT < __END__, FALSE) AS IN_WINDOW FROM c4
),
kept0 AS (SELECT * FROM c5 WHERE SET_ASIDE_CLASS IS NULL AND IN_WINDOW),
kept AS (
  SELECT k.*, COUNT(*) OVER (PARTITION BY k.TASK_ID) AS ROWS_FOR_TASK,
    ROW_NUMBER() OVER (PARTITION BY k.TASK_ID ORDER BY k.RESPONSE_COMPLETED_AT DESC, k.TASK_RESPONSE_ID) AS RN
  FROM kept0 k
),
ded AS (SELECT * FROM kept WHERE RN = 1),
chain AS (
  SELECT d.TASK_RESPONSE_ID AS CUR_ID, d.TASK_RESPONSE_ID AS NODE_ID, d.EDIT_OF_ID AS PREV_ID, 0 AS DEPTH FROM ded d
  UNION ALL
  SELECT c.CUR_ID, t.ID, t.EDIT_OF_ID, c.DEPTH + 1
  FROM chain c JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASK_RESPONSES t ON t.ID = c.PREV_ID
  WHERE c.DEPTH < 25 AND t.CREATED_AT >= DATEADD('day', -(__SCAN_DAYS__ + 6), CURRENT_TIMESTAMP())
),
roots AS (SELECT CUR_ID, NODE_ID AS ROOT_ID, (PREV_ID IS NULL) AS IS_TRUE_ROOT, DEPTH FROM chain QUALIFY ROW_NUMBER() OVER (PARTITION BY CUR_ID ORDER BY DEPTH DESC) = 1),
rootlog AS (
  SELECT r.CUR_ID, COALESCE(ARRAY_SIZE(TRY_PARSE_JSON(TO_VARCHAR(t.METADATA:userEventLog))), 0) AS ROOT_LOG_EVENTS
  FROM roots r JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASK_RESPONSES t ON t.ID = r.ROOT_ID AND t.CREATED_AT >= DATEADD('day', -(__SCAN_DAYS__ + 6), CURRENT_TIMESTAMP())
)
"""
    WI_SQL_RESP_SCOPE = WI_SCOPE_CTE + """
SELECT d.TASK_RESPONSE_ID, d.TASK_ID, d.PROJECT_ID, d.PROJECT_NAME, d.USER_ID, d.EUID,
  d.STATUS, IFF(d.STATUS IN (__DELIVERED__), 'delivered', 'rejected') AS STATUS_CLASS,
  d.RESPONSE_CREATED_AT, d.RESPONSE_COMPLETED_AT, d.EDIT_OF_ID,
  d.HAS_EVENT_LOG_KEY, d.LOG_EVENTS,
  rt.ROOT_ID AS ROOT_RESPONSE_ID, rt.IS_TRUE_ROOT, d.ROWS_FOR_TASK AS ROWS_FOR_TASK_IN_WINDOW,
  CASE WHEN d.LOG_EVENTS > 0 THEN d.TASK_RESPONSE_ID WHEN COALESCE(rl.ROOT_LOG_EVENTS, 0) > 0 THEN rt.ROOT_ID ELSE NULL END AS LOG_SOURCE_RESPONSE_ID,
  COALESCE(rt.DEPTH, 0) AS CHAIN_DEPTH
FROM ded d LEFT JOIN roots rt ON rt.CUR_ID = d.TASK_RESPONSE_ID LEFT JOIN rootlog rl ON rl.CUR_ID = d.TASK_RESPONSE_ID
"""
    WI_SQL_SET_ASIDE = WI_SCOPE_CTE + """
SELECT c.TASK_RESPONSE_ID, c.TASK_ID, c.PROJECT_ID, c.PROJECT_NAME, c.USER_ID, c.EUID, c.STATUS,
  c.RESPONSE_CREATED_AT, c.RESPONSE_COMPLETED_AT, c.COPIED_FROM_ID, c.TSECS AS TIME_SPENT_IN_SECS, c.DWELL_S AS CREATED_TO_COMPLETED_S,
  COALESCE(c.SET_ASIDE_CLASS, 'no_completed_at_cannot_window') AS SET_ASIDE_CLASS
FROM c5 c
WHERE c.SET_ASIDE_CLASS IS NOT NULL OR (c.RESPONSE_COMPLETED_AT IS NULL AND c.STATUS IN (__DELIVERED__))
"""
    WI_SQL_EVENTS = """
WITH tr AS (
    SELECT r.USER_ID, r.EUID, r.PROJECT_ID, r.TASK_ID, r.TASK_RESPONSE_ID, r.RESPONSE_CREATED_AT, r.RESPONSE_COMPLETED_AT, r.EDIT_OF_ID, r.ROOT_RESPONSE_ID,
        r.LOG_SOURCE_RESPONSE_ID, TRY_PARSE_JSON(TO_VARCHAR(t.METADATA:userEventLog)) AS EVENT_LOG
    FROM HEX_DATA.__WORKER_INVESTIGATION.RESP_SCOPE r
    JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASK_RESPONSES t ON t.ID = r.LOG_SOURCE_RESPONSE_ID
        AND t.CREATED_AT >= DATEADD('day', -(__SCAN_DAYS__ + 6), CURRENT_TIMESTAMP())
    WHERE r.EUID IN (__EUIDS__) AND r.LOG_SOURCE_RESPONSE_ID IS NOT NULL
),
ev AS (
    SELECT tr.*, f.index AS EVENT_INDEX, f.value AS E,
        IFF(TYPEOF(f.value:destinationItem) = 'VARCHAR', TRY_PARSE_JSON(f.value:destinationItem::string), f.value:destinationItem) AS DEST,
        IFF(TYPEOF(f.value:sourceItem) = 'VARCHAR', TRY_PARSE_JSON(f.value:sourceItem::string), f.value:sourceItem) AS SRC
    FROM tr, LATERAL FLATTEN(input => tr.EVENT_LOG) f
)
SELECT
    ev.USER_ID, ev.EUID, ev.PROJECT_ID, p.NAME AS PROJECT_NAME, ev.TASK_ID, ev.TASK_RESPONSE_ID,
    ev.RESPONSE_CREATED_AT, ev.RESPONSE_COMPLETED_AT, ev.EDIT_OF_ID,
    ev.EVENT_INDEX,
    TO_TIMESTAMP_NTZ(TRY_TO_NUMBER(ev.E:timestamp::string), 3) AS EVENT_TIME,
    ev.E:action::string AS ACTION,
    ev.E:os::string AS OS,
    ev.E:text::string AS EVENT_TEXT,
    LENGTH(ev.E:text::string) AS TEXT_LENGTH,
    ev.E:originalTextLength::number AS ORIGINAL_TEXT_LENGTH,
    SHA2(ev.E:text::string, 256) AS TEXT_SHA256,
    ev.DEST:itemId::string AS DEST_ITEM_ID,
    NULLIF(TRIM(ev.DEST:itemLabel::string), '') AS DEST_ITEM_LABEL,
    ev.DEST:specialLocation::string AS DEST_SPECIAL_LOCATION,
    ev.SRC:itemId::string AS SRC_ITEM_ID,
    NULLIF(TRIM(ev.SRC:itemLabel::string), '') AS SRC_ITEM_LABEL,
    ev.SRC:specialLocation::string AS SRC_SPECIAL_LOCATION,
    ev.E:pasteSignals AS PASTE_SIGNALS,
    ev.E:pasteSignals:totalSignals::number AS TOTAL_PASTE_SIGNALS,
    TYPEOF(ev.E:destinationItem) AS DEST_RAW_TYPE,
    TYPEOF(ev.E:sourceItem) AS SRC_RAW_TYPE,
    (LENGTH(ev.E:text::string) >= __LOG_CAP__ OR COALESCE(ev.E:originalTextLength::number, 0) > LENGTH(ev.E:text::string)) AS TEXT_CAPPED,
    GREATEST(COALESCE(LENGTH(ev.E:text::string), 0), COALESCE(ev.E:originalTextLength::number, 0)) AS TRUE_TEXT_LENGTH,
    ev.ROOT_RESPONSE_ID, ev.LOG_SOURCE_RESPONSE_ID
FROM ev
LEFT JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.PROJECTS p ON p.ID = ev.PROJECT_ID
"""
    def _wi_fill(s):
        return (s.replace("__EUIDS__", WI_EU_LIST).replace("__SCAN_DAYS__", str(int(SCAN_BOUND_DAYS))).replace("__WINDOW_DAYS__", str(int(WINDOW_DAYS)))
                 .replace("__STATUSES__", ", ".join(str(int(x)) for x in DELIVERED_STATUSES + REJECTED_STATUSES))
                 .replace("__DELIVERED__", ", ".join(str(int(x)) for x in DELIVERED_STATUSES)).replace("__LOG_CAP__", str(int(LOG_TEXT_CAP))).replace("__END__", WI_END_SQL))

    wi_table_rows['RESP_SCOPE'] = wi_refresh('RESP_SCOPE', _wi_fill(WI_SQL_RESP_SCOPE), native_euid=True, filtered=False)
    wi_table_rows['SET_ASIDE'] = wi_refresh('SET_ASIDE', _wi_fill(WI_SQL_SET_ASIDE), native_euid=True, filtered=False)
    # RESP_ORIGIN: one row per response in scope, saying whether it was submitted through the API (read by the PROJECT_SHAPE view, which marks projects whose
    # responses all came that way). Stored here so that the view, which both apps read on every load, does not have to read TASK_RESPONSES itself.
    # The value is as of this run, like the rest of the scope.
    WI_SQL_RESP_ORIGIN = """
SELECT r.TASK_RESPONSE_ID, r.EUID, COALESCE(tr.STATUS_CHANGE_REASON = 'Submitted via API', FALSE) AS API_SUBMITTED
FROM HEX_DATA.__WORKER_INVESTIGATION.RESP_SCOPE r
LEFT JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASK_RESPONSES tr ON tr.ID = r.TASK_RESPONSE_ID
  AND tr.CREATED_AT >= (SELECT DATEADD(day, -1, MIN(r.RESPONSE_CREATED_AT)) FROM HEX_DATA.__WORKER_INVESTIGATION.RESP_SCOPE r WHERE __WHO__)
WHERE __WHO__
"""
    wi_table_rows['RESP_ORIGIN'] = wi_refresh('RESP_ORIGIN', WI_SQL_RESP_ORIGIN.replace('__WHO__', 'r.EUID IN (%s)' % WI_EU_LIST), native_euid=True, filtered=False)
    # Workers analyzed before this table existed have no rows in it yet: fill them once. Two runs doing this at the same time can write a row twice; the view reads one value per response.
    _wi_ro_who = 'r.EUID NOT IN (SELECT EUID FROM %s.RESP_ORIGIN)' % WI_SCHEMA
    if int(wi_dc.query("SELECT COUNT(*) AS N FROM %s.RESP_SCOPE r WHERE %s" % (WI_SCHEMA, _wi_ro_who)).iloc[0, 0]):
        wi_dc.query("INSERT INTO %s.RESP_ORIGIN SELECT * FROM (%s)" % (WI_SCHEMA, WI_SQL_RESP_ORIGIN.replace('__WHO__', _wi_ro_who)))
        print('RESP_ORIGIN: filled for the workers analyzed earlier')
    wi_table_rows['EVENTS'] = wi_refresh('EVENTS', _wi_fill(WI_SQL_EVENTS), native_euid=True, filtered=False)
    print(wi_table_rows)

    wi_dc.query("CREATE TABLE IF NOT EXISTS %s.WORKERS_ANALYSED (EUID STRING, USER_ID STRING, WINDOW_START TIMESTAMP_NTZ, WINDOW_END TIMESTAMP_NTZ, LAST_RUN_ID STRING, LAST_RUN_AT TIMESTAMP_NTZ)" % WI_SCHEMA)
    wi_dc.query("DELETE FROM %s.WORKERS_ANALYSED WHERE EUID IN (%s)" % (WI_SCHEMA, WI_EU_LIST))
    wi_dc.query("INSERT INTO %s.WORKERS_ANALYSED SELECT UPPER(EUID), ID, DATEADD('day', -%d, CURRENT_TIMESTAMP()), %s, %s, CURRENT_TIMESTAMP() FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.USERS WHERE UPPER(EUID) IN (%s)" % (WI_SCHEMA, int(WINDOW_DAYS), WI_END_SQL, wi_sqlstr(RUN_ID), WI_EU_LIST))
    # Per-project count of what was set aside (the method's "N delivery-copy rows on P projects set aside"; here for every class)
    wi_dc.query("CREATE OR REPLACE VIEW %s.SET_ASIDE_SUMMARY AS SELECT EUID, SET_ASIDE_CLASS, PROJECT_ID, ANY_VALUE(PROJECT_NAME) AS PROJECT_NAME, COUNT(*) AS ROWS_SET_ASIDE, COUNT(DISTINCT TASK_ID) AS TASKS FROM %s.SET_ASIDE GROUP BY EUID, SET_ASIDE_CLASS, PROJECT_ID" % (WI_SCHEMA, WI_SCHEMA))
    _sc = wi_dc.query("SELECT (SELECT COUNT(*) FROM %s.RESP_SCOPE WHERE EUID IN (%s)) AS TASKS_IN_SCOPE, (SELECT COUNT(*) FROM %s.RESP_SCOPE WHERE EUID IN (%s) AND ROOT_RESPONSE_ID <> TASK_RESPONSE_ID) AS WITH_REVIEWER_VERSION, "
                      "(SELECT COUNT(*) FROM %s.RESP_SCOPE WHERE EUID IN (%s) AND ROWS_FOR_TASK_IN_WINDOW > 1) AS TASKS_COLLAPSED, (SELECT COUNT(*) FROM %s.RESP_SCOPE WHERE EUID IN (%s) AND LOG_SOURCE_RESPONSE_ID IS NULL) AS WITHOUT_LOG, "
                      "(SELECT COUNT(*) FROM %s.RESP_SCOPE WHERE EUID IN (%s) AND LOG_SOURCE_RESPONSE_ID <> TASK_RESPONSE_ID) AS LOG_FROM_ROOT" % ((WI_SCHEMA, WI_EU_LIST) * 5))
    print('scope:', _sc.to_dict('records')[0])
    print('set aside:', wi_dc.query("SELECT SET_ASIDE_CLASS AS CLASS, COUNT(*) AS ROWS_ FROM %s.SET_ASIDE WHERE EUID IN (%s) GROUP BY 1 ORDER BY 1" % (WI_SCHEMA, WI_EU_LIST)).to_dict('records'))
    wi_mark('Per-worker tables: EVENTS, RESP_SCOPE, WORKERS_ANALYSED')
    wi_done_events = RUN_ID
