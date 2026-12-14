# Cell 4: Settings
# type CODE, cellId 593948a4-2faf-4fbb-9de8-590970587d2d
# app tab: Tab 1

from datetime import datetime, timezone

# The numbers below that are set to a WIS_ name come from the component "Worker Investigation: Settings" (imported as this project's first cell): change them there.
MODEL = 'jev-latest'             # Surge LLM proxy decision model (TypeSafe Jev)
PROMPT_VERSION = 'jev-v3'        # paste-label prompt (unchanged in stage 7, so the label cache stays valid)
CONTEXT_PROMPT_VERSION = 'jev-v4'  # field context (purpose + AI rule over instructions AND every item text, as of submission) and the leg (ii) "conforms" call
CONFORMS_PROMPT_VERSION = CONTEXT_PROMPT_VERSION + '.c2'   # leg (ii) question; '.c2' asks whether the delivered text was produced in response to the artifact, not whether it contains it
FIELD_RULE_SOURCE = 'detector'   # 'detector': field rules come from the LLM detector's field labels (mirrored by the detector cell; no model call here) | 'jev': this pipeline asks Jev itself (the earlier behaviour)
DETECTOR_VERSION = 'detector-v1'  # version of the mapping from the detector's labels to this pipeline's purpose and rule; rows are stored in FIELD_PURPOSE under it
FIELD_RULE_VERSION = DETECTOR_VERSION if FIELD_RULE_SOURCE == 'detector' else CONTEXT_PROMPT_VERSION   # the FIELD_PURPOSE / FIELD_CONTEXT version the views read
DETECTOR_URL = 'https://surge-ai-stef-dev--llm-detector-platform-field-labels.us-east.modal.run/'   # GET ?project_id=...; needs the project secrets TEXT_SCORE_TOKEN_ID / TEXT_SCORE_TOKEN_SECRET
DETECTOR_REFRESH_HOURS = WIS_DETECTOR_REFRESH_HOURS   # a project's mirrored labels are asked again after this many hours (FORCE_RERUN asks again now)
# TEMPORARY local overrides of a field's purpose, for gaps in the detector's labels. Empty by default; every entry should say why and when it can go.
# Applied only where the detector says the worker writes the field. Rows carry PURPOSE_SOURCE = 'override' and the reason in PURPOSE_BASIS; STATUS.FIELD_PURPOSE_OVERRIDE_ROWS counts them. To undo: empty this list and run all.
FIELD_PURPOSE_OVERRIDES = [
]
DAILY_SPEND_CAP_USD = WIS_DAILY_SPEND_CAP_USD   # estimated spend per UTC day (RUN_LEDGER) at which inference stops for the rest of the day (Ruben, 2026-12-10: headroom for bulk requests; before: 20)
RUN_INFERENCE_SETTING = True      # the switch. RUN_INFERENCE (what the cells read) is this AND the daily cap not reached AND the run not idle; it is set at the end of this cell. False: no cell calls the proxy and no ledger spend row is written; every Jev step still completes on whatever is cached and counts what it skipped in INFERENCE_SKIPPED
FORCE_RERUN = False              # True: delete this MODEL + version cache rows and ask everything again
FORCE_REBUILD = False            # True: rebuild every per-worker table even if it was built recently with the same workers, SQL and window
REBUILD_AFTER_MINUTES = WIS_REBUILD_AFTER_MINUTES   # a per-worker table built less than this many minutes ago with the same workers, SQL and window is not rebuilt (see BUILD_STATE); 0 always rebuilds
RUN_ID = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + __import__('uuid').uuid4().hex[:4]      # start time (UTC) plus four random characters: the app can start a run at any moment, so two runs may start in the same second
try:
    WI_DISPATCHED = (hex_run_context == 'api-triggered')      # True: the app started this run for a request just made (see the request queue block below)
except NameError:
    WI_DISPATCHED = False
MANUAL_WORKER_EUIDS = []         # HAND RUNS ONLY: workers to build or refresh now, with MANUAL_WINDOW_END / MANUAL_WINDOW_DAYS; pending requests are then left alone. Keep EMPTY in the published version:
                                 # with it empty the run takes its workers and window from the REQUESTS table (see the request queue block below), or does nothing when no request is pending.
                                 # WORKER_EUIDS (what the cells read) is set at the end of this cell; other workers' rows are left alone
REQUEST_STALE_MINUTES = WIS_REQUEST_STALE_MINUTES   # a request still 'running' this long after it was claimed is taken to belong to a run that died: back to pending once, then failed
REQUEST_MAX_ATTEMPTS = WIS_REQUEST_MAX_ATTEMPTS   # how many runs may claim one request
REQUEST_MAX_WINDOW_DAYS = WIS_WINDOW_MAX_DAYS   # a request for a longer window is failed with a message
REQUEST_MAX_WORKERS_PER_RUN = WIS_RUN_MAX_WORKERS   # a run claims at most this many workers, so it stays under REQUEST_STALE_MINUTES (Ruben, 2026-12-10: 3, because the apps now default to a 120-day window; 5 workers took 36 minutes at 120 days and 14 at 30 days); the rest wait for the next run
REQUEST_MAX_PARALLEL_RUNS = WIS_RUN_MAX_PARALLEL   # a run that finishes while people's requests are still waiting starts the next run itself, unless this many other runs are already analyzing
WI_PIPELINE_PROJECT = '01a233cd-4b50-709a-9960-ab00a4bec040'   # this project: the run started for the requests still waiting (project secret HEX_RUN_TOKEN; without it they wait for the next scheduled run)
ENQUEUE_REQUESTS = []            # HAND TESTS ONLY: (worker, window start 'YYYY-MM-DD' or None, window end or None) rows written to REQUESTS as pending at the start of this run. Keep EMPTY in the published version
HOT_LIST_ENABLED = True          # hot list (Ruben, 2026-12-04): the top workers by average AI-detection z-score are saved once per UTC day (table HOT_LIST) and kept analyzed through the request queue. False: no list, no automatic requests
HOT_LIST_SIZE = WIS_HOT_LIST_SIZE   # how many workers the list holds
HOT_MIN_WORKED_USD = WIS_HOT_MIN_WORKED_USD   # floor: paid plus pending earnings, all time, in dollars (work done, whether or not it has been paid out yet)
HOT_MIN_SCORED = WIS_HOT_MIN_SCORED   # at least this many responses with an AI-detection z-score
HOT_RECENT_DAYS = WIS_HOT_RECENT_DAYS   # a submission within this many days (the default review window, so a listed worker can be analyzed)
HOT_AUTO_PER_RUN = WIS_HOT_AUTO_PER_RUN   # at most this many automatic requests waiting or running at once, so a run stays short; a person's requests are not counted and go first
HOT_REFRESH_HOURS = WIS_HOT_REFRESH_HOURS   # a list member is analyzed again when the last analysis is older than this AND the worker has submitted since, or when its analysis covers fewer days than MANUAL_WINDOW_DAYS (Ruben, 2026-12-11); also the gap between two automatic requests for one worker
HOT_REQUESTED_BY = 'hot list (automatic)'   # REQUESTED_BY on the automatic requests
MAX_WORKERS = WIS_LLM_MAX_PARALLEL_CALLS   # concurrent proxy calls (the model allows 10)
LLM_URL = 'https://app-llmproxy.surgehq.ai/api/llm_proxy/typesafe/v1/systemone'

MANUAL_WINDOW_END = datetime.now(timezone.utc).strftime('%Y-%m-%d')   # hand runs: 'YYYY-MM-DD'; the review window is the WINDOW_DAYS days ending at the END of this date (default today). Requested runs take both dates from the request. WINDOW_END / WINDOW_DAYS (what the cells read) are set at the end of this cell
# Scope (method: delivered work = statuses 2/5/7, rejected = 9; the review window is on completed_at)
MANUAL_WINDOW_DAYS = WIS_WINDOW_DEFAULT_DAYS   # hand runs, the hot list's automatic requests, and the default for a request without dates: review window length, days, on completed_at (Ruben, 2026-12-10: 120, the apps' default; before: 30)
SCAN_BOUND_DAYS_MIN = WIS_SCAN_BOUND_MIN_DAYS   # SCAN_BOUND_DAYS (set at the end of this cell) is the larger of this and WINDOW_DAYS + WIS_SCAN_BOUND_EXTRA_DAYS
DELIVERED_STATUSES = (2, 5, 7)
REJECTED_STATUSES = (9,)
# Text caps
LOG_TEXT_CAP = WIS_LOG_TEXT_CAP  # the copy/paste log stores at most this many characters per event
ROOT_LABEL_MAX_CHARS = WIS_ROOT_LABEL_MAX_CHARS   # delivered root text sent to the nomination (label) call is cut here (flagged when cut)
CONFORMS_ARTIFACT_MAX_CHARS = WIS_CONFORMS_ARTIFACT_MAX_CHARS   # artifact text sent to the leg (ii) "conforms" call
CONFORMS_DELIVERED_MAX_CHARS = WIS_CONFORMS_DELIVERED_MAX_CHARS   # delivered root text sent to the leg (ii) "conforms" call
ITEM_TEXT_MAX_CHARS = WIS_ITEM_TEXT_MAX_CHARS   # per item, text shown to the field-rule question
ITEMS_SECTION_MAX_CHARS = 2000000  # all item texts together in the field-rule question; effectively no cut, because long rule text is now asked in parts (flagged if ever cut)

# ---- Request queue (stage 11) --------------------------------------------------------------------------------------------------------
# The app writes one row per request to REQUESTS (worker, who asked, window as absolute UTC dates). A run with MANUAL_WORKER_EUIDS empty claims pending requests here,
# before anything else, and the rest of the notebook then runs for those workers with the requests' window. One run handles ONE window: the oldest pending request's
# window and every other pending request with the same dates; requests with other dates wait for the next run. With nothing pending the run is idle: every later
# cell is skipped (WI_IDLE) and nothing is spent. Two overlapping runs cannot take the same request: a request is claimed by an UPDATE that only matches
# STATUS = 'pending' and stamps this RUN_ID, and only rows carrying this RUN_ID are processed. A request left 'running' by a run that died is put back to
# 'pending' after REQUEST_STALE_MINUTES (once; the second time it is marked 'failed'). The last cell ("Request queue: finish") marks the claimed requests 'done'.
# Runs the app starts (2026-12-09): after writing a request the app starts a run of this project through the Hex API (WI_DISPATCHED) and stamps REQUESTS.DISPATCHED_AT,
# so the request does not wait for the next scheduled run. Such a run takes people's requests only: it adds nothing from the hot list and claims no automatic request,
# and its Datadog and exposure steps read its own workers only. It can overlap a scheduled run or another started run, so no run claims a request for a worker that
# another run is analyzing; that request waits for a later run. When the app cannot start a run, the request waits for the next scheduled run, as before.
# Bulk requests (2026-12-10): the app "Suspicious Workers Investigation" writes one request per pasted worker, all with one BATCH_ID, and starts runs. A run claims at most
# REQUEST_MAX_WORKERS_PER_RUN workers: a one-worker request first, then bulk requests, then the hot list's automatic ones. A run that finishes while people's requests are
# still waiting starts the next run itself ("Request queue: finish"), so a long list does not wait for the next scheduled run (every 15 minutes).
import hextoolkit as wi_rq_hextoolkit
wi_rq_dc = wi_rq_hextoolkit.get_data_connection("Snowflake")
WI_RQ_S = 'HEX_DATA.__WORKER_INVESTIGATION'
def wi_rq_lit(s):
    return "'" + str(s).replace("\\", "\\\\").replace("'", "\\'").replace("{", "\\u007b") + "'"
def wi_rq_rows(sql):
    df = wi_rq_dc.query(sql)
    df.columns = [str(c).upper() for c in df.columns]
    return df.to_dict('records')
wi_rq_dc.query("CREATE SCHEMA IF NOT EXISTS %s" % WI_RQ_S)
wi_rq_dc.query("CREATE TABLE IF NOT EXISTS %s.REQUESTS (REQUEST_ID STRING DEFAULT UUID_STRING(), WORKER STRING, EUID STRING, USER_ID STRING, REQUESTED_BY STRING, REQUESTED_AT TIMESTAMP_NTZ DEFAULT SYSDATE(), "
             "WINDOW_START DATE, WINDOW_END DATE, STATUS STRING DEFAULT 'pending', RUN_ID STRING, STARTED_AT TIMESTAMP_NTZ, FINISHED_AT TIMESTAMP_NTZ, ERROR STRING, NOTE STRING, ATTEMPTS NUMBER DEFAULT 0)" % WI_RQ_S)
if not len(wi_rq_dc.query("SELECT 1 FROM HEX_DATA.INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = '__WORKER_INVESTIGATION' AND TABLE_NAME = 'REQUESTS' AND COLUMN_NAME = 'DISPATCHED_AT'")):
    wi_rq_dc.query("ALTER TABLE %s.REQUESTS ADD COLUMN DISPATCHED_AT TIMESTAMP_NTZ" % WI_RQ_S)      # when the app started a run for the request; NULL: it waits for a scheduled run (Hex's SQL parser rejects ADD COLUMN IF NOT EXISTS)
if not len(wi_rq_dc.query("SELECT 1 FROM HEX_DATA.INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = '__WORKER_INVESTIGATION' AND TABLE_NAME = 'REQUESTS' AND COLUMN_NAME = 'BATCH_ID'")):
    wi_rq_dc.query("ALTER TABLE %s.REQUESTS ADD COLUMN BATCH_ID STRING" % WI_RQ_S)      # set on bulk requests (one id per submitted list); NULL: a one-worker request or the hot list's

# ---- Hot list (2026-12-04) ---------------------------------------------------------------------------------------------------------------
# The rule for who is on the list is this one query; its numbers are the HOT_* settings above. Gates: a submission of the worker's own (time spent, session data,
# not a copy and not through the API) in the last HOT_RECENT_DAYS days; paid plus pending earnings
# of at least HOT_MIN_WORKED_USD, all time (work logs paid, awaiting approval or with a payout in flight; rejected and stale logs do not count); at least HOT_MIN_SCORED responses
# with an AI-detection z-score (work_reviews review_kind 19); approved, not site-blocked or soft-banned. The gates only decide who is eligible: the order is the average z-score, highest first.
def wi_hot_list_sql():
    return """
WITH recent AS (
  SELECT DISTINCT USER_ID FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASK_RESPONSES
  WHERE STATUS IN (2, 5, 7, 9) AND COMPLETED_AT >= DATEADD('day', -%d, SYSDATE())
    AND COALESCE(TIME_SPENT_IN_SECS, 0) > 0 AND COPIED_FROM_ID IS NULL AND STATUS_CHANGE_REASON IS NOT NULL AND STATUS_CHANGE_REASON NOT ILIKE '%%via API%%' AND STATUS_CHANGE_REASON NOT ILIKE '%%external API%%' AND NOT (METADATA IS NULL OR TO_VARCHAR(METADATA) IN ('{}', ''))   -- the worker's own sessions only: no copies, no API submissions
),
e AS (
  SELECT w.USER_ID, SUM(w.AMOUNT_IN_CENTS) / 100.0 AS WORKED_USD
  FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.WORK_LOGS w
  WHERE w.STATUS IN (1, 2, 3) AND w.DELETED_AT IS NULL AND NOT w._FIVETRAN_DELETED AND w.USER_ID IN (SELECT USER_ID FROM recent)
  GROUP BY 1 HAVING SUM(w.AMOUNT_IN_CENTS) >= %d
),
s AS (
  SELECT tr.USER_ID, AVG(wr.SCORE) AS Z_AVG, COUNT(DISTINCT wr.TASK_RESPONSE_ID) AS N_RESPONSES
  FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.WORK_REVIEWS wr
  JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASK_RESPONSES tr ON tr.ID = wr.TASK_RESPONSE_ID
  WHERE wr.REVIEW_KIND = 19 AND wr.SCORE IS NOT NULL AND NOT COALESCE(wr._FIVETRAN_DELETED, FALSE) AND tr.USER_ID IN (SELECT USER_ID FROM e)
  GROUP BY 1 HAVING COUNT(DISTINCT wr.TASK_RESPONSE_ID) >= %d
)
SELECT TO_DATE(SYSDATE()), ROW_NUMBER() OVER (ORDER BY s.Z_AVG DESC, u.EUID), UPPER(u.EUID), u.ID, s.Z_AVG, s.N_RESPONSES, e.WORKED_USD
FROM s JOIN e ON e.USER_ID = s.USER_ID
JOIN ANALYTICS.PUBLIC.DIM_WORKERS dw ON dw.ID = s.USER_ID
JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.USERS u ON u.ID = s.USER_ID
WHERE dw.IS_APPROVED_WORKER AND dw.SITE_BLOCKED_AT IS NULL AND NOT COALESCE(dw.SOFT_BANNED, FALSE)
  AND NOT EXISTS (SELECT 1 FROM %s.HOT_LIST WHERE LIST_DATE = TO_DATE(SYSDATE()))
QUALIFY ROW_NUMBER() OVER (ORDER BY s.Z_AVG DESC, u.EUID) <= %d
""" % (int(HOT_RECENT_DAYS), int(round(100 * float(HOT_MIN_WORKED_USD))), int(HOT_MIN_SCORED), WI_RQ_S, int(HOT_LIST_SIZE))

def wi_hot_due_sql(limit):
    """Members of the latest list that need an analysis now, best rank first. The window is the default one ending today; a worker whose current coverage is longer keeps that length
    (a run replaces a worker's window, so a shorter automatic refresh would drop days a reviewer asked for)."""
    return """
SELECT h.EUID, h.EUID, h.USER_ID, %s,
       DATEADD('day', -(GREATEST(%d, LEAST(%d, COALESCE(DATEDIFF('day', c.COVERED_FROM_DATE, c.COVERED_TO_DATE) + 1, 0))) - 1), TO_DATE(SYSDATE())), TO_DATE(SYSDATE())
FROM %s.HOT_LIST h
LEFT JOIN %s.COVERAGE c ON c.EUID = h.EUID
LEFT JOIN (
  SELECT COALESCE(EUID, UPPER(TRIM(WORKER))) AS K, COUNT_IF(STATUS IN ('pending', 'running')) AS BUSY,
         COUNT_IF(REQUESTED_BY = %s AND REQUESTED_AT >= DATEADD('hour', -%d, SYSDATE())) AS RECENT_AUTO
  FROM %s.REQUESTS GROUP BY 1
) q ON q.K = h.EUID
LEFT JOIN (
  SELECT USER_ID, MAX(COMPLETED_AT) AS LAST_AT FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASK_RESPONSES
  WHERE STATUS IN (2, 5, 7, 9) AND CREATED_AT >= DATEADD('day', -120, SYSDATE())
    AND USER_ID IN (SELECT USER_ID FROM %s.HOT_LIST WHERE LIST_DATE = (SELECT MAX(LIST_DATE) FROM %s.HOT_LIST))
  GROUP BY 1
) t ON t.USER_ID = h.USER_ID
WHERE h.LIST_DATE = (SELECT MAX(LIST_DATE) FROM %s.HOT_LIST)
  AND COALESCE(q.BUSY, 0) = 0 AND COALESCE(q.RECENT_AUTO, 0) = 0
  AND (c.EUID IS NULL OR (c.ANALYZED_AT < DATEADD('hour', -%d, SYSDATE()) AND t.LAST_AT > c.ANALYZED_AT)
       OR DATEDIFF('day', c.COVERED_FROM_DATE, c.COVERED_TO_DATE) + 1 < %d)
ORDER BY h.LIST_RANK
LIMIT %d
""" % (wi_rq_lit(HOT_REQUESTED_BY), int(MANUAL_WINDOW_DAYS), int(REQUEST_MAX_WINDOW_DAYS), WI_RQ_S, WI_RQ_S, wi_rq_lit(HOT_REQUESTED_BY), int(HOT_REFRESH_HOURS), WI_RQ_S, WI_RQ_S, WI_RQ_S, WI_RQ_S,
       int(HOT_REFRESH_HOURS), int(MANUAL_WINDOW_DAYS), int(limit))

for _rq_w, _rq_ws, _rq_we in ENQUEUE_REQUESTS:      # hand tests of the queue path: written as pending requests, then claimed like any other
    wi_rq_dc.query("INSERT INTO %s.REQUESTS (WORKER, REQUESTED_BY, WINDOW_START, WINDOW_END) SELECT %s, 'ENQUEUE_REQUESTS (hand test)', %s, %s" % (
        WI_RQ_S, wi_rq_lit(_rq_w), ('TO_DATE(%s)' % wi_rq_lit(_rq_ws)) if _rq_ws else 'NULL', ('TO_DATE(%s)' % wi_rq_lit(_rq_we)) if _rq_we else 'NULL'))
WI_REQUESTS = []                 # the requests this run claimed (dicts: REQUEST_ID, EUID, WINDOW_START, WINDOW_END)
WI_RUN_NOTES = []                # notes written on the claimed requests when they finish (for example: inference skipped, daily cap reached)
if MANUAL_WORKER_EUIDS:
    WI_RUN_MODE = 'manual'
    WORKER_EUIDS = [str(e).strip().upper() for e in MANUAL_WORKER_EUIDS]
    WINDOW_END, WINDOW_DAYS = MANUAL_WINDOW_END, int(MANUAL_WINDOW_DAYS)
else:
    # 1. requests left 'running' by a run that never finished: back to pending once, then failed
    wi_rq_dc.query("UPDATE %s.REQUESTS SET STATUS = IFF(COALESCE(ATTEMPTS, 0) >= %d, 'failed', 'pending'), "
                 "ERROR = IFF(COALESCE(ATTEMPTS, 0) >= %d, 'the pipeline run did not finish (run ' || COALESCE(RUN_ID, '?') || '), tried ' || COALESCE(ATTEMPTS, 0) || ' times', NULL), "
                 "FINISHED_AT = IFF(COALESCE(ATTEMPTS, 0) >= %d, SYSDATE(), NULL), RUN_ID = IFF(COALESCE(ATTEMPTS, 0) >= %d, RUN_ID, NULL) "
                 "WHERE STATUS = 'running' AND STARTED_AT < DATEADD('minute', -%d, SYSDATE())" % (WI_RQ_S, REQUEST_MAX_ATTEMPTS, REQUEST_MAX_ATTEMPTS, REQUEST_MAX_ATTEMPTS, REQUEST_MAX_ATTEMPTS, int(REQUEST_STALE_MINUTES)))
    # 2. resolve the worker (EUID or user id) and default the window ('last WINDOW_DAYS days' ending today, UTC) on pending rows that lack them
    wi_rq_dc.query("UPDATE %s.REQUESTS r SET EUID = UPPER(u.EUID), USER_ID = u.ID FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.USERS u "
                 "WHERE r.STATUS = 'pending' AND r.EUID IS NULL AND (UPPER(u.EUID) = UPPER(TRIM(r.WORKER)) OR u.ID = TRIM(r.WORKER))" % WI_RQ_S)
    wi_rq_dc.query("UPDATE %s.REQUESTS SET WINDOW_END = COALESCE(WINDOW_END, TO_DATE(SYSDATE())), WINDOW_START = COALESCE(WINDOW_START, DATEADD('day', -%d, COALESCE(WINDOW_END, TO_DATE(SYSDATE())))) "
                 "WHERE STATUS = 'pending' AND (WINDOW_START IS NULL OR WINDOW_END IS NULL)" % (WI_RQ_S, int(MANUAL_WINDOW_DAYS) - 1))
    # 3. requests that can never run: fail them now, with the reason
    wi_rq_dc.query("UPDATE %s.REQUESTS SET STATUS = 'failed', FINISHED_AT = SYSDATE(), ERROR = CASE WHEN EUID IS NULL THEN 'worker not found: no user has this EUID or id' "
                 "WHEN WINDOW_END < WINDOW_START THEN 'the window ends before it starts' WHEN WINDOW_END > TO_DATE(SYSDATE()) THEN 'the window ends in the future' "
                 "ELSE 'the window is longer than %d days' END "
                 "WHERE STATUS = 'pending' AND (EUID IS NULL OR WINDOW_END < WINDOW_START OR WINDOW_END > TO_DATE(SYSDATE()) OR DATEDIFF('day', WINDOW_START, WINDOW_END) + 1 > %d)" % (WI_RQ_S, int(REQUEST_MAX_WINDOW_DAYS), int(REQUEST_MAX_WINDOW_DAYS)))
    # 3b. Hot list (Ruben, 2026-12-04): the top HOT_LIST_SIZE workers by average AI-detection z-score are kept analyzed. Once per UTC day the list is computed and saved in HOT_LIST
    # (the app's worker list reads the latest day, so the order holds still while someone reviews). Each run then queues up to HOT_AUTO_PER_RUN list members that need an analysis:
    # never analyzed, or analyzed more than HOT_REFRESH_HOURS ago AND with a submission since, or covering fewer days than MANUAL_WINDOW_DAYS. They go through REQUESTS like any other request (REQUESTED_BY = HOT_REQUESTED_BY),
    # at most one automatic request per worker per HOT_REFRESH_HOURS, and none while that worker has a request waiting or running. A failure here never stops the queue.
    if HOT_LIST_ENABLED and not WI_DISPATCHED:      # a run the app started stays short: the hot list is left to the scheduled runs
        try:
            wi_rq_dc.query("CREATE TABLE IF NOT EXISTS %s.HOT_LIST (LIST_DATE DATE, LIST_RANK NUMBER, EUID STRING, USER_ID STRING, Z_AVG FLOAT, N_RESPONSES NUMBER, WORKED_USD FLOAT, CREATED_AT TIMESTAMP_NTZ DEFAULT SYSDATE())" % WI_RQ_S)
            if not wi_rq_rows("SELECT 1 AS X FROM %s.HOT_LIST WHERE LIST_DATE = TO_DATE(SYSDATE()) LIMIT 1" % WI_RQ_S):
                wi_rq_dc.query("INSERT INTO %s.HOT_LIST (LIST_DATE, LIST_RANK, EUID, USER_ID, Z_AVG, N_RESPONSES, WORKED_USD) %s" % (WI_RQ_S, wi_hot_list_sql()))
                print('hot list saved for today (UTC):', wi_rq_rows("SELECT COUNT(*) AS N FROM %s.HOT_LIST WHERE LIST_DATE = TO_DATE(SYSDATE())" % WI_RQ_S)[0]['N'], 'workers')
            _hot_busy = int(wi_rq_rows("SELECT COUNT(*) AS N FROM %s.REQUESTS WHERE REQUESTED_BY = %s AND STATUS IN ('pending', 'running')" % (WI_RQ_S, wi_rq_lit(HOT_REQUESTED_BY)))[0]['N'])
            _hot_slots = max(0, int(HOT_AUTO_PER_RUN) - _hot_busy)
            if _hot_slots:
                wi_rq_dc.query("INSERT INTO %s.REQUESTS (WORKER, EUID, USER_ID, REQUESTED_BY, WINDOW_START, WINDOW_END) %s" % (WI_RQ_S, wi_hot_due_sql(_hot_slots)))
            print('hot list: automatic requests waiting or running before this run =', _hot_busy, '| open slots =', _hot_slots)
        except Exception as _hot_e:
            print('HOT LIST step failed (the queue goes on):', type(_hot_e).__name__, str(_hot_e)[:500])
    # 4. claim: the first pending request's window, and the first REQUEST_MAX_WORKERS_PER_RUN workers waiting with the same window. A person's request goes before the hot list's automatic ones
    # Not claimable: a request for a worker another run is analyzing right now (two runs must never rebuild one worker's rows at the same time), and, in a run the app started, the hot list's automatic requests.
    _rq_free = "COALESCE(EUID, '') NOT IN (SELECT COALESCE(EUID, '') FROM %s.REQUESTS WHERE STATUS = 'running')" % WI_RQ_S + ((" AND COALESCE(REQUESTED_BY, '') <> %s" % wi_rq_lit(HOT_REQUESTED_BY)) if WI_DISPATCHED else '')
    # Queue order: a one-worker request (0), then bulk requests (1, BATCH_ID set), then the hot list's automatic ones (2); within a kind, oldest first.
    # At most REQUEST_MAX_WORKERS_PER_RUN workers are claimed (2026-12-10). Two runs started together can pick the same workers; only one UPDATE then matches, and the
    # other run picks again (a run the app started also waits a few random seconds first, so the picks rarely collide).
    import time as _rq_time, random as _rq_random
    _rq_kind = "IFF(REQUESTED_BY = %s, 2, IFF(BATCH_ID IS NOT NULL, 1, 0))" % wi_rq_lit(HOT_REQUESTED_BY)
    if WI_DISPATCHED:
        _rq_time.sleep(_rq_random.uniform(0, 8))
    for _rq_try in range(3):
        _rq_first = wi_rq_rows("SELECT TO_VARCHAR(WINDOW_START) AS WS, TO_VARCHAR(WINDOW_END) AS WE FROM %s.REQUESTS WHERE STATUS = 'pending' AND %s ORDER BY %s, REQUESTED_AT, REQUEST_ID LIMIT 1" % (WI_RQ_S, _rq_free, _rq_kind))
        if not _rq_first:
            break
        _rq_win = "WINDOW_START = TO_DATE(%s) AND WINDOW_END = TO_DATE(%s)" % (wi_rq_lit(_rq_first[0]['WS']), wi_rq_lit(_rq_first[0]['WE']))
        _rq_pick = [r['EUID'] for r in wi_rq_rows("SELECT EUID FROM %s.REQUESTS WHERE STATUS = 'pending' AND EUID IS NOT NULL AND %s AND %s GROUP BY EUID ORDER BY MIN(%s), MIN(REQUESTED_AT), EUID LIMIT %d"
                                                  % (WI_RQ_S, _rq_win, _rq_free, _rq_kind, int(REQUEST_MAX_WORKERS_PER_RUN)))]
        if not _rq_pick:
            break
        wi_rq_dc.query("UPDATE %s.REQUESTS SET STATUS = 'running', RUN_ID = %s, STARTED_AT = SYSDATE(), ATTEMPTS = COALESCE(ATTEMPTS, 0) + 1, ERROR = NULL, NOTE = NULL "
                     "WHERE STATUS = 'pending' AND %s AND EUID IN (%s) AND %s" % (WI_RQ_S, wi_rq_lit(RUN_ID), _rq_win, ', '.join(wi_rq_lit(e) for e in _rq_pick), _rq_free))
        WI_REQUESTS = wi_rq_rows("SELECT REQUEST_ID, EUID, TO_VARCHAR(WINDOW_START) AS WINDOW_START, TO_VARCHAR(WINDOW_END) AS WINDOW_END FROM %s.REQUESTS WHERE RUN_ID = %s AND STATUS = 'running'" % (WI_RQ_S, wi_rq_lit(RUN_ID)))
        if WI_REQUESTS:
            break
        _rq_time.sleep(_rq_random.uniform(2, 6))      # another run took these workers: pick again
    if WI_REQUESTS:
        WI_RUN_MODE = 'requests'
        WORKER_EUIDS = sorted(set(r['EUID'] for r in WI_REQUESTS))
        WINDOW_END = WI_REQUESTS[0]['WINDOW_END']
        WINDOW_DAYS = (datetime.strptime(WI_REQUESTS[0]['WINDOW_END'], '%Y-%m-%d') - datetime.strptime(WI_REQUESTS[0]['WINDOW_START'], '%Y-%m-%d')).days + 1
    else:
        WI_RUN_MODE = 'idle'
        WORKER_EUIDS = []
        WINDOW_END, WINDOW_DAYS = MANUAL_WINDOW_END, int(MANUAL_WINDOW_DAYS)
WI_IDLE = (WI_RUN_MODE == 'idle')    # True: nothing to analyse; every later code cell skips itself
SCAN_BOUND_DAYS = max(int(SCAN_BOUND_DAYS_MIN), int(WINDOW_DAYS) + int(WIS_SCAN_BOUND_EXTRA_DAYS))   # TASK_RESPONSES is only pruned on CREATED_AT: every scan is bounded by it (must be >= WINDOW_DAYS)

# ---- Daily spend cap -------------------------------------------------------------------------------------------------------------------
# Estimated spend so far today (UTC) comes from RUN_LEDGER. At or above DAILY_SPEND_CAP_USD, inference is off for this run: the Jev steps complete on what is cached,
# count what they skipped (INFERENCE_SKIPPED) and the requests are still completed, with a note. wi_cap_ok() (helpers cell) asks again before each inference step.
def wi_spent_today():
    try:
        return float(wi_rq_rows("SELECT COALESCE(SUM(EST_USD), 0) AS USD FROM %s.RUN_LEDGER WHERE STARTED_AT >= TO_DATE(SYSDATE())" % WI_RQ_S)[0]['USD'] or 0)
    except Exception as _e:
        if 'does not exist' in str(_e):
            return 0.0
        raise
WI_SPENT_AT_START = 0.0 if WI_IDLE else wi_spent_today()
RUN_INFERENCE = bool(RUN_INFERENCE_SETTING) and not WI_IDLE and WI_SPENT_AT_START < float(DAILY_SPEND_CAP_USD)
if RUN_INFERENCE_SETTING and not WI_IDLE and not RUN_INFERENCE:
    WI_RUN_NOTES.append('inference skipped: daily spend cap reached ($%.2f of $%.2f spent today, UTC)' % (WI_SPENT_AT_START, float(DAILY_SPEND_CAP_USD)))

print('RUN MODE =', WI_RUN_MODE, '| started by the app =', WI_DISPATCHED, '| requests claimed =', len(WI_REQUESTS), '| workers =', WORKER_EUIDS, '| window:', WINDOW_DAYS, 'days ending', WINDOW_END, '| scan bound', SCAN_BOUND_DAYS)
print('RUN_INFERENCE =', RUN_INFERENCE, '(setting %s; spent today $%.4f of cap $%.2f)' % (RUN_INFERENCE_SETTING, WI_SPENT_AT_START, float(DAILY_SPEND_CAP_USD)), '| FORCE_REBUILD =', FORCE_REBUILD, '| REBUILD_AFTER_MINUTES =', REBUILD_AFTER_MINUTES)
print(MODEL, PROMPT_VERSION, CONTEXT_PROMPT_VERSION, FIELD_RULE_SOURCE, FIELD_RULE_VERSION, FORCE_RERUN, RUN_ID, MAX_WORKERS)
