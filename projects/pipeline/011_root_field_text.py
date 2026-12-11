# Cell 11: ROOT_FIELD_TEXT
# type CODE, cellId 3f26f2aa-daf3-40be-905d-2d5de099c037

if WI_IDLE:
    print('idle run (no pending request): cell skipped')
else:
    _wi_dep_wi_done_root = wi_done_timing  # runs after the previous step (Hex may otherwise reorder independent cells)
    # ROOT_FIELD_TEXT: for each response in scope, walk the EDIT_OF_ID chain to the worker's own (root) version and store the root and the current text per field.
    # Reviewers create new versions (the current one is the reviewer's edit wherever a review exists); the root (EDIT_OF_ID IS NULL) is the worker's own text.
    WI_SQL_CHAIN = """
WITH RECURSIVE chain AS (
  SELECT r.TASK_RESPONSE_ID AS CUR_ID, r.TASK_RESPONSE_ID AS NODE_ID, r.EDIT_OF_ID AS PREV_ID, 0 AS DEPTH
  FROM HEX_DATA.__WORKER_INVESTIGATION.RESP_SCOPE r
  UNION ALL
  SELECT c.CUR_ID, t.ID, t.EDIT_OF_ID, c.DEPTH + 1
  FROM chain c JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASK_RESPONSES t ON t.ID = c.PREV_ID
  WHERE c.DEPTH < 25 AND t.CREATED_AT >= DATEADD('day', -96, CURRENT_TIMESTAMP())
)
"""
    # The chain is already walked once, in RESP_SCOPE (ROOT_RESPONSE_ID, IS_TRUE_ROOT, CHAIN_DEPTH); walking it again here per batch of 12 responses was the
    # slowest step of a first build (up to 2 minutes per batch). WI_SQL_CHAIN stays for REVIEW_EVENTS, which needs every version in the chain.
    WI_SQL_ROOT = """
WITH roots AS (SELECT TASK_RESPONSE_ID AS CUR_ID, COALESCE(ROOT_RESPONSE_ID, TASK_RESPONSE_ID) AS ROOT_ID, COALESCE(IS_TRUE_ROOT, FALSE) AS IS_TRUE_ROOT, COALESCE(CHAIN_DEPTH, 0) AS DEPTH FROM HEX_DATA.__WORKER_INVESTIGATION.RESP_SCOPE),
ids AS (SELECT CUR_ID AS ID FROM roots UNION SELECT ROOT_ID FROM roots),
ft AS (
  SELECT ir.TASK_RESPONSE_ID, ir.ITEM_ID, LEFT(COALESCE(ir.TEXT, ''), 50000) AS TXT
  FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.ITEM_RESPONSES ir JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.ITEMS i ON i.ID = ir.ITEM_ID
  WHERE ir.TASK_RESPONSE_ID IN (SELECT ID FROM ids) AND ir.CREATED_AT >= DATEADD('day', -96, CURRENT_TIMESTAMP())
    AND ir.DELETED_AT IS NULL AND NOT COALESCE(ir._FIVETRAN_DELETED, FALSE) AND NOT COALESCE(i.IS_COPY_PASTE_LOG, FALSE)
),
dest AS (SELECT DISTINCT TASK_RESPONSE_ID, DEST_ITEM_ID AS ITEM_ID FROM HEX_DATA.__WORKER_INVESTIGATION.EVENTS WHERE ACTION = 'pasted' AND DEST_ITEM_ID IS NOT NULL),
pairs AS (SELECT CUR_ID, ROOT_ID, DEPTH, IS_TRUE_ROOT, CUR_ID AS VID FROM roots UNION SELECT CUR_ID, ROOT_ID, DEPTH, IS_TRUE_ROOT, ROOT_ID FROM roots),
keys AS (SELECT DISTINCT p.CUR_ID, p.ROOT_ID, p.DEPTH, p.IS_TRUE_ROOT, f.ITEM_ID FROM pairs p JOIN ft f ON f.TASK_RESPONSE_ID = p.VID)
SELECT k.CUR_ID AS TASK_RESPONSE_ID, k.ROOT_ID AS ROOT_RESPONSE_ID, s.PROJECT_ID, k.ITEM_ID, it.LABEL AS ITEM_LABEL,
  LEFT(TRIM(REGEXP_REPLACE(REGEXP_REPLACE(COALESCE(it.TEXT, ''), '<[^>]+>', ' '), '[[:space:]]+', ' ')), 300) AS QUESTION_TEXT,
  COALESCE(fr.TXT, '') AS ROOT_TEXT, COALESCE(fc.TXT, '') AS CURRENT_TEXT,
  LENGTH(COALESCE(fr.TXT, '')) AS ROOT_LEN, LENGTH(COALESCE(fc.TXT, '')) AS CURRENT_LEN,
  (COALESCE(fr.TXT, '') <> COALESCE(fc.TXT, '')) AS TEXT_DIFFERS,
  k.DEPTH AS CHAIN_DEPTH, k.IS_TRUE_ROOT, (k.CUR_ID <> k.ROOT_ID) AS REVIEWER_EDITED_VERSION
FROM keys k
JOIN HEX_DATA.__WORKER_INVESTIGATION.RESP_SCOPE s ON s.TASK_RESPONSE_ID = k.CUR_ID
JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.ITEMS it ON it.ID = k.ITEM_ID
LEFT JOIN ft fr ON fr.TASK_RESPONSE_ID = k.ROOT_ID AND fr.ITEM_ID = k.ITEM_ID
LEFT JOIN ft fc ON fc.TASK_RESPONSE_ID = k.CUR_ID AND fc.ITEM_ID = k.ITEM_ID
WHERE COALESCE(fr.TXT, '') <> '' OR COALESCE(fc.TXT, '') <> ''
   OR EXISTS (SELECT 1 FROM dest d WHERE d.TASK_RESPONSE_ID = k.CUR_ID AND d.ITEM_ID = k.ITEM_ID)
"""
    # Incremental: rows exist per current response id (a reviewer edit creates a new current id, so it is recomputed). FORCE_RERUN clears the table for these workers first.
    _rt_cols = wi_table_columns('ROOT_FIELD_TEXT')
    if _rt_cols and FORCE_RERUN:
        wi_dc.query("DELETE FROM %s.ROOT_FIELD_TEXT WHERE EUID IN (%s)" % (WI_SCHEMA, WI_EU_LIST))
    _rt_have = set()
    # Responses already computed with this exact SQL (ROOT_FIELD_TEXT_DONE). A response whose fields hold no text writes no row to ROOT_FIELD_TEXT, so the table
    # alone cannot say it was done; without this list such a response was rescanned from the raw tables on every run.
    _rt_sha = _wi_sha(WI_SQL_ROOT)
    wi_dc.query("CREATE TABLE IF NOT EXISTS %s.ROOT_FIELD_TEXT_DONE (EUID STRING, TASK_RESPONSE_ID STRING, SQL_SHA STRING, RUN_ID STRING, DONE_AT TIMESTAMP_NTZ)" % WI_SCHEMA)
    if not _rt_cols or FORCE_RERUN or FORCE_REBUILD:
        wi_dc.query("DELETE FROM %s.ROOT_FIELD_TEXT_DONE WHERE EUID IN (%s)" % (WI_SCHEMA, WI_EU_LIST) if _rt_cols else "DELETE FROM %s.ROOT_FIELD_TEXT_DONE" % WI_SCHEMA)
    if _rt_cols and FORCE_REBUILD and not FORCE_RERUN:
        wi_dc.query("DELETE FROM %s.ROOT_FIELD_TEXT WHERE EUID IN (%s)" % (WI_SCHEMA, WI_EU_LIST))
    if _rt_cols:
        wi_dc.query("DELETE FROM %s.ROOT_FIELD_TEXT WHERE EUID IN (%s) AND TASK_RESPONSE_ID NOT IN (SELECT TASK_RESPONSE_ID FROM %s.RESP_SCOPE)" % (WI_SCHEMA, WI_EU_LIST, WI_SCHEMA))
        _rt_have = set(wi_dc.query("SELECT DISTINCT TASK_RESPONSE_ID AS T FROM %s.ROOT_FIELD_TEXT_DONE WHERE EUID IN (%s) AND SQL_SHA = '%s'" % (WI_SCHEMA, WI_EU_LIST, _rt_sha))['T'])
        _rt_stale = wi_dc.query("SELECT COUNT(DISTINCT TASK_RESPONSE_ID) AS N FROM %s.ROOT_FIELD_TEXT WHERE EUID IN (%s) AND TASK_RESPONSE_ID NOT IN (SELECT TASK_RESPONSE_ID FROM %s.ROOT_FIELD_TEXT_DONE WHERE SQL_SHA = '%s')" % (WI_SCHEMA, WI_EU_LIST, WI_SCHEMA, _rt_sha)).iloc[0, 0]
        if int(_rt_stale):      # rows written by an earlier version of this SQL (or before the done list existed): recompute them
            wi_dc.query("DELETE FROM %s.ROOT_FIELD_TEXT WHERE EUID IN (%s) AND TASK_RESPONSE_ID NOT IN (SELECT TASK_RESPONSE_ID FROM %s.ROOT_FIELD_TEXT_DONE WHERE SQL_SHA = '%s')" % (WI_SCHEMA, WI_EU_LIST, WI_SCHEMA, _rt_sha))
    _rt_scope = wi_dc.query("SELECT TASK_RESPONSE_ID AS T, RESPONSE_CREATED_AT AS C FROM %s.RESP_SCOPE WHERE EUID IN (%s) ORDER BY RESPONSE_CREATED_AT" % (WI_SCHEMA, WI_EU_LIST))
    _rt_new = [(r['T'], r['C']) for _, r in _rt_scope.iterrows() if r['T'] not in _rt_have]
    for _i in range(0, len(_rt_new), 150):
        _chunk = _rt_new[_i:_i + 150]
        _ids = ', '.join("'%s'" % t for t, _ in _chunk)
        # strftime, not str(): a timestamp on an exact second prints with no fraction, and cutting str() at 23 characters then left a broken time zone suffix
        _lo = "'%s'::timestamp_ntz" % pd.to_datetime(min(c for _, c in _chunk)).strftime('%Y-%m-%d %H:%M:%S.%f')[:23]
        _hi = "'%s'::timestamp_ntz" % pd.to_datetime(max(c for _, c in _chunk)).strftime('%Y-%m-%d %H:%M:%S.%f')[:23]
        _sql = WI_SQL_ROOT.replace("HEX_DATA.__WORKER_INVESTIGATION.RESP_SCOPE", "__RS__")
        _sql = wi_filter(_sql)
        _sql = _sql.replace("__RS__", "(SELECT * FROM %s.RESP_SCOPE WHERE TASK_RESPONSE_ID IN (%s))" % (WI_SCHEMA, _ids))
        _sql = _sql.replace("t.CREATED_AT >= DATEADD('day', -96, CURRENT_TIMESTAMP())", "t.CREATED_AT BETWEEN DATEADD('day', -2, %s) AND DATEADD('day', 2, %s)" % (_lo, _hi))
        _sql = _sql.replace("ir.CREATED_AT >= DATEADD('day', -96, CURRENT_TIMESTAMP())", "ir.CREATED_AT BETWEEN DATEADD('day', -45, %s) AND DATEADD('day', 2, %s)" % (_lo, _hi))      # the root version is older than the delivered one: look well back
        wi_append('ROOT_FIELD_TEXT', _sql)
        wi_dc.query("INSERT INTO %s.ROOT_FIELD_TEXT_DONE SELECT EUID, TASK_RESPONSE_ID, '%s', %s, SYSDATE() FROM %s.RESP_SCOPE WHERE TASK_RESPONSE_ID IN (%s)" % (WI_SCHEMA, _rt_sha, wi_sqlstr(RUN_ID), WI_SCHEMA, _ids))
    _rt = wi_dc.query("SELECT COUNT(DISTINCT TASK_RESPONSE_ID) AS RESP, COUNT(DISTINCT IFF(REVIEWER_EDITED_VERSION, TASK_RESPONSE_ID, NULL)) AS EDITED, COUNT(*) AS FIELDS, COUNT_IF(TEXT_DIFFERS) AS DIFF FROM %s.ROOT_FIELD_TEXT WHERE EUID IN (%s)" % (WI_SCHEMA, WI_EU_LIST))
    print('ROOT_FIELD_TEXT (new responses computed: %d):' % len(_rt_new), _rt.to_dict('records')[0])
    wi_mark('ROOT_FIELD_TEXT')
    wi_done_root = RUN_ID
