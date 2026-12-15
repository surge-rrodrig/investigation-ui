# Cell 5: LLM helpers (proxy call, JSON insert, ledger, per-worker refresh)
# type CODE, cellId 0f817b49-9696-4eaa-ab9a-4390bb8455df

# Shared helpers for the two inference steps. SURGE_LLM_TOKEN is a Hex project secret (a Python variable); it is never printed or stored.
import json, time, random, hashlib, re
import requests
import pandas as pd
import hextoolkit
from concurrent.futures import ThreadPoolExecutor

_wi_raw = hextoolkit.get_data_connection("Snowflake")
# The window ends at the end of WINDOW_END (default today). Every bounded scan in the pipeline is written as DATEADD('day', -N, CURRENT_TIMESTAMP()); this wrapper counts those back from the window end instead.
WI_END_SQL = "DATEADD('day', 1, TO_TIMESTAMP_NTZ('%s'))" % WINDOW_END
_WI_DATEADD_RE = re.compile(r"DATEADD\('day', (-[^,]+?), CURRENT_TIMESTAMP\(\)\)")
# Timings: every query through wi_dc is recorded (offset from the start of the run, seconds, first 120 characters); wi_mark(label) closes a cell; wi_flush_timings() writes RUN_TIMINGS.
wi_timings = []
_wi_t0 = time.time()
_wi_last_mark = [_wi_t0]
def wi_scan_days(n):
    """The literal scan bounds -96 / -95 days assume SCAN_BOUND_DAYS = 90; with a longer window they grow by the same amount."""
    return str(int(n) - (int(SCAN_BOUND_DAYS) - 90)) if n.strip() in ('-96', '-95') and int(SCAN_BOUND_DAYS) > 90 else n
class _WIConn:
    def query(self, sql, *a, **k):
        t = time.time()
        try:
            return _wi_raw.query(_WI_DATEADD_RE.sub(lambda m: "DATEADD('day', %s, %s)" % (wi_scan_days(m.group(1)), WI_END_SQL), sql), *a, **k)
        finally:
            wi_timings.append(('query', round(t - _wi_t0, 2), round(time.time() - t, 2), ' '.join(str(sql).split())[:120]))
wi_dc = _WIConn()

def wi_mark(label):
    """Call at the end of a cell: records the cell's wall-clock time (queries, Python and proxy calls together)."""
    now = time.time()
    wi_timings.append(('cell', round(_wi_last_mark[0] - _wi_t0, 2), round(now - _wi_last_mark[0], 2), label))
    _wi_last_mark[0] = now
    print('cell time: %.1f s  (%s)' % (wi_timings[-1][2], label))

def wi_flush_timings():
    """Write this run's timings to RUN_TIMINGS (one row per query and per cell). Never fails the run."""
    try:
        _wi_raw.query("CREATE TABLE IF NOT EXISTS %s.RUN_TIMINGS (RUN_ID STRING, SEQ NUMBER, KIND STRING, OFFSET_S FLOAT, SECONDS FLOAT, TEXT STRING, EUIDS STRING, WINDOW_END STRING, RUN_INFERENCE BOOLEAN)" % WI_SCHEMA)
        rows = [{'s': i, 'k': t[0], 'o': t[1], 'd': t[2], 't': t[3]} for i, t in enumerate(wi_timings)]
        for i in range(0, len(rows), 200):
            _wi_raw.query("INSERT INTO %s.RUN_TIMINGS SELECT %s, f.value:s::number, f.value:k::string, f.value:o::float, f.value:d::float, f.value:t::string, %s, %s, %s FROM TABLE(FLATTEN(PARSE_JSON(%s))) f" % (
                WI_SCHEMA, wi_sqlstr(RUN_ID), wi_sqlstr(WI_EU_LIST), wi_sqlstr(WINDOW_END), 'TRUE' if RUN_INFERENCE else 'FALSE', wi_sqlstr(json.dumps(rows[i:i + 200]))))
        print('timings written: %d rows, %.0f s since the helpers cell' % (len(rows), time.time() - _wi_t0))
    except Exception as e:
        print('timings not written:', wi_mask(repr(e))[:300])
WI_SCHEMA = 'HEX_DATA.__WORKER_INVESTIGATION'
WI_USD_PER_M_INPUT = {'jev-latest': 0.042, 'jev-preview': 0.042, 'typesafe/jev-1.13': 0.042}   # output tokens are free

def wi_mask(s):
    s = str(s)
    return s.replace(SURGE_LLM_TOKEN, '***') if SURGE_LLM_TOKEN else s

def wi_sqlstr(s):
    # SQL string literal. Backslashes and quotes are escaped; every "{" is written as the unicode escape \u007b so Hex's Jinja pass over the statement never sees "{{ ... }}" inside pasted or item text.
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'").replace("{", "\\u007b") + "'"

WI_CAP = {'hit': False}
def wi_cap_ok():
    """Asked before each inference step: False when inference is off or today's estimated spend (UTC, RUN_LEDGER) has reached DAILY_SPEND_CAP_USD; the step then completes on its cache and records what it skipped."""
    if not RUN_INFERENCE or WI_CAP['hit']:
        return False
    _spent = wi_spent_today()
    if _spent >= float(DAILY_SPEND_CAP_USD):
        WI_CAP['hit'] = True
        print('DAILY SPEND CAP reached: $%.4f spent today (UTC) of $%.2f; inference steps are skipped for the rest of this run' % (_spent, float(DAILY_SPEND_CAP_USD)))
        return False
    return True

def wi_post(body, timeout=180, tries=3):
    if not RUN_INFERENCE:      # belt and braces: the Jev cells already skip their calls when inference is off
        return None, 'skipped, inference off', None
    """POST one request to the proxy. Returns (json, None, status) or (None, error text, status).
    Retries up to `tries` times with backoff on 429, 5xx and timeouts or connection errors."""
    err, code = None, None
    for k in range(tries):
        try:
            r = requests.post(LLM_URL, headers={'Authorization': 'Bearer ' + SURGE_LLM_TOKEN, 'Content-Type': 'application/json'}, json=body, timeout=timeout)
            code = r.status_code
            if code == 200:
                return r.json(), None, code
            err = 'HTTP %s: %s' % (code, wi_mask(r.text[:300]))
            if code not in (429, 500, 502, 503, 504):
                return None, err, code
        except (requests.Timeout, requests.ConnectionError) as e:
            err, code = wi_mask(repr(e))[:300], None
        time.sleep((2 ** k) * 2 + random.random())
    return None, err, code

def wi_insert_json(table, columns, select_exprs, rows, chunk=40, unless=None):
    """INSERT rows (list of dicts) through one JSON literal per chunk: INSERT ... SELECT ... FROM TABLE(FLATTEN(PARSE_JSON('...'))).
    unless: a condition on t (a row already in the table) and f (the new row) that is true when both have the same key. A new row whose key the table already holds is not inserted,
    so two runs that work out the same cache entry at the same time store it once (runs can overlap, and the cache tables have no unique key)."""
    for i in range(0, len(rows), chunk):
        lit = wi_sqlstr(json.dumps(rows[i:i + chunk]))
        wi_dc.query("INSERT INTO %s.%s (%s) SELECT %s FROM TABLE(FLATTEN(PARSE_JSON(%s))) f%s" % (WI_SCHEMA, table, columns, select_exprs, lit,
                           (" WHERE NOT EXISTS (SELECT 1 FROM %s.%s t WHERE %s)" % (WI_SCHEMA, table, unless)) if unless else ""))

def wi_write_ledger(step, considered, sent, hits, errors, pt, ct, notes, version=None):
    if not RUN_INFERENCE:      # inference off: no spend row
        return
    """Exactly one ledger row per step per run (guarded by NOT EXISTS on RUN_ID + STEP), zero-call runs included."""
    version = version or PROMPT_VERSION
    rate = WI_USD_PER_M_INPUT.get(MODEL)
    usd = 'NULL' if rate is None else repr(round(pt * rate / 1e6, 8))
    started = datetime.strptime(RUN_ID[:16], '%Y%m%dT%H%M%SZ').strftime('%Y-%m-%d %H:%M:%S')
    wi_dc.query(
        "INSERT INTO %s.RUN_LEDGER (RUN_ID, STEP, MODEL, PROMPT_VERSION, FORCE_RERUN, STARTED_AT, ROWS_CONSIDERED, ROWS_SENT, CACHE_HITS, PROMPT_TOKENS, COMPLETION_TOKENS, EST_AI_CREDITS, EST_USD, NOTES, ERRORS) "
        "SELECT %s, %s, %s, %s, %s, '%s'::timestamp_ntz, %d, %d, %d, %d, %d, NULL, %s, %s, %d "
        "WHERE NOT EXISTS (SELECT 1 FROM %s.RUN_LEDGER WHERE RUN_ID = %s AND STEP = %s)" % (
            WI_SCHEMA, wi_sqlstr(RUN_ID), wi_sqlstr(step), wi_sqlstr(MODEL), wi_sqlstr(version), 'TRUE' if FORCE_RERUN else 'FALSE', started,
            considered, sent, hits, pt, ct, usd, wi_sqlstr(notes), errors, WI_SCHEMA, wi_sqlstr(RUN_ID), wi_sqlstr(step)))

def wi_skip(step, n, notes):
    """Inference is off: record how many requests this step would have needed (visible in INFERENCE_SKIPPED and STATUS), never treated as clean."""
    wi_dc.query("CREATE TABLE IF NOT EXISTS %s.INFERENCE_SKIPPED (RUN_ID STRING, STEP STRING, ITEMS_SKIPPED NUMBER, NOTES STRING, MODEL STRING, SKIPPED_AT TIMESTAMP_NTZ)" % WI_SCHEMA)
    wi_dc.query("DELETE FROM %s.INFERENCE_SKIPPED WHERE RUN_ID = %s AND STEP = %s" % (WI_SCHEMA, wi_sqlstr(RUN_ID), wi_sqlstr(step)))
    wi_dc.query("INSERT INTO %s.INFERENCE_SKIPPED SELECT %s, %s, %d, %s, %s, CURRENT_TIMESTAMP()" % (WI_SCHEMA, wi_sqlstr(RUN_ID), wi_sqlstr(step), int(n), wi_sqlstr(notes), wi_sqlstr(MODEL)))
    print('INFERENCE OFF: %s skipped %d request(s): %s' % (step, n, notes))

# ---- per-worker tables -------------------------------------------------------------------------------------------------------------
# Every per-worker table carries EUID. A run deletes and re-inserts only the workers in WORKER_EUIDS (CREATE TABLE IF NOT EXISTS first),
# so analysing a second worker never wipes the first. Derived selects read EVENTS / RESP_SCOPE / TIMING through a filter on the same workers.
WI_EU_LIST = ", ".join("'%s'" % e.strip().upper().replace("'", "") for e in WORKER_EUIDS) or "''"
_WI_BASE_RE = re.compile(r"HEX_DATA\.__WORKER_INVESTIGATION\.(EVENTS|RESP_SCOPE|TIMING)\b")

def wi_filter(sql):
    return _WI_BASE_RE.sub(lambda m: "(SELECT * FROM %s.%s WHERE EUID IN (%s))" % (WI_SCHEMA, m.group(1), WI_EU_LIST), sql)

def wi_table_columns(table):
    """Column names of a pipeline table, [] if it does not exist. Read from an empty select: INFORMATION_SCHEMA lookups took 2 to 20 seconds each."""
    try:
        return [str(c).upper() for c in wi_dc.query("SELECT * FROM %s.%s WHERE FALSE" % (WI_SCHEMA, table)).columns]
    except Exception as e:
        if 'does not exist' in str(e) or 'not authorized' in str(e):
            return []
        raise

def wi_ensure(table, full):
    """Create the table from the select's shape if it is missing; drop it first if it is an old single-worker table without EUID."""
    cols = wi_table_columns(table)
    if cols and 'EUID' not in cols:          # one-off migration of a single-worker table
        wi_dc.query("DROP TABLE %s.%s" % (WI_SCHEMA, table))
        cols = []
    if cols:
        new_cols = [str(c).upper() for c in wi_dc.query("SELECT * FROM (%s) WHERE FALSE" % full).columns]
        if [c.upper() for c in cols] != new_cols:
            wi_dc.query("DROP TABLE %s.%s" % (WI_SCHEMA, table))
            cols = []
    if not cols:
        wi_dc.query("CREATE TABLE IF NOT EXISTS %s.%s AS SELECT * FROM (%s) WHERE FALSE" % (WI_SCHEMA, table, full))
    return cols

def wi_with_euid(sel, native_euid):
    return sel if native_euid else "SELECT r.EUID AS EUID, q.* FROM (%s) q JOIN %s.RESP_SCOPE r ON r.TASK_RESPONSE_ID = q.TASK_RESPONSE_ID" % (sel, WI_SCHEMA)

def wi_append(table, select_sql, native_euid=False):
    """Insert the select's rows (already restricted by the caller) without deleting first; used for incremental tables."""
    full = wi_with_euid(select_sql, native_euid)
    wi_ensure(table, full)
    wi_dc.query("INSERT INTO %s.%s SELECT * FROM (%s)" % (WI_SCHEMA, table, full))

# ---- skip tables that are already built ----------------------------------------------------------------------------------------------
# BUILD_STATE has one row per build of a per-worker table: the workers, a hash of the exact SQL and window, and when. wi_refresh skips a table when the
# same workers + SQL + window were built less than REBUILD_AFTER_MINUTES ago and nothing earlier in this run was rebuilt. FORCE_REBUILD rebuilds everything.
def _wi_sha(x):
    return hashlib.sha256(x.encode('utf-8')).hexdigest()[:32]

_wi_raw.query("CREATE TABLE IF NOT EXISTS %s.BUILD_STATE (TABLE_NAME STRING, EUIDS STRING, SQL_SHA STRING, CODE_SHA STRING, ROWS_BUILT NUMBER, BUILT_AT TIMESTAMP_NTZ, RUN_ID STRING)" % WI_SCHEMA)
_wi_bs = wi_dc.query("SELECT TABLE_NAME AS T, EUIDS AS E, SQL_SHA AS S, CODE_SHA AS C, ROWS_BUILT AS N, DATEDIFF('minute', BUILT_AT, SYSDATE()) AS AGE FROM %s.BUILD_STATE QUALIFY ROW_NUMBER() OVER (PARTITION BY TABLE_NAME, EUIDS ORDER BY BUILT_AT DESC) = 1" % WI_SCHEMA)
_wi_bs.columns = [str(c).upper() for c in _wi_bs.columns]
wi_build_state = {(r['T'], r['E']): (r['S'], r['C'], int(r['N']), int(r['AGE'])) for r in _wi_bs.to_dict('records')}
wi_code_built = {}
for (_t, _e), _v in wi_build_state.items():
    wi_code_built.setdefault(_t, set()).add(_v[1])
wi_rebuilt = []      # tables rebuilt in this run, in order
wi_skipped = []      # tables skipped in this run

def wi_refresh(table, select_sql, native_euid=False, filtered=True):
    """Refresh one per-worker table for WORKER_EUIDS. select_sql must return TASK_RESPONSE_ID (EUID is added by joining RESP_SCOPE) unless native_euid.
    Skipped when the same workers, SQL and window were built recently (see BUILD_STATE)."""
    sel = wi_filter(select_sql) if filtered else select_sql
    full = wi_with_euid(sel, native_euid)
    sql_sha = _wi_sha(full + '|' + WINDOW_END)
    code_sha = _wi_sha(full.replace(WI_EU_LIST, '<EUIDS>').replace(WINDOW_END, '<END>'))
    st = wi_build_state.get((table, WI_EU_LIST))
    if st and not FORCE_REBUILD and not wi_rebuilt and st[0] == sql_sha and st[3] <= REBUILD_AFTER_MINUTES:
        wi_skipped.append(table)
        print('wi_refresh: %s skipped, built %d min ago with the same workers, SQL and window (%d rows)' % (table, st[3], st[2]))
        return st[2]
    cols = None
    if code_sha not in wi_code_built.get(table, set()):      # new or changed SQL: check the table's shape (2 queries); otherwise the shape is known to match
        cols = wi_table_columns(table)
        if cols and 'EUID' not in cols:          # one-off migration of a single-worker table
            wi_dc.query("DROP TABLE %s.%s" % (WI_SCHEMA, table)); cols = []
        if cols:                                  # schema drift (a stage added or renamed columns): rebuild the table from the new shape
            new_cols = [str(c).upper() for c in wi_dc.query("SELECT * FROM (%s) WHERE FALSE" % full).columns]
            if [c.upper() for c in cols] != new_cols:
                print('wi_refresh: %s columns changed (%d -> %d); table rebuilt (other workers rows are recreated on their next run)' % (table, len(cols), len(new_cols)))
                wi_dc.query("DROP TABLE %s.%s" % (WI_SCHEMA, table)); cols = []
        if not cols:
            wi_dc.query("DELETE FROM %s.BUILD_STATE WHERE TABLE_NAME = '%s'" % (WI_SCHEMA, table))      # the table is new or was dropped: no earlier build of it stands
            wi_dc.query("CREATE TABLE IF NOT EXISTS %s.%s AS SELECT * FROM (%s) WHERE FALSE" % (WI_SCHEMA, table, full))
    wi_dc.query("DELETE FROM %s.%s WHERE EUID IN (%s)" % (WI_SCHEMA, table, WI_EU_LIST))
    wi_dc.query("INSERT INTO %s.%s SELECT * FROM (%s)" % (WI_SCHEMA, table, full))
    n = int(wi_dc.query("SELECT COUNT(*) AS N FROM %s.%s WHERE EUID IN (%s)" % (WI_SCHEMA, table, WI_EU_LIST)).iloc[0, 0])
    wi_dc.query("INSERT INTO %s.BUILD_STATE SELECT '%s', %s, '%s', '%s', %d, SYSDATE(), %s" % (WI_SCHEMA, table, wi_sqlstr(WI_EU_LIST), sql_sha, code_sha, n, wi_sqlstr(RUN_ID)))
    wi_rebuilt.append(table)
    wi_code_built.setdefault(table, set()).add(code_sha)
    return n

wi_table_rows = {}
