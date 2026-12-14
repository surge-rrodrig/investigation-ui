# Cell 17: Request analysis: write the requests
# type CODE, cellId 742746e0-8d05-57d3-862b-7c6fa73552a1

# "Request analysis": puts every listed worker into the pipeline's queue (table REQUESTS), one row per worker, all with one BATCH_ID.
# Only for typed IDs: the hot list is kept analyzed by the pipeline itself. A worker that already has a request waiting or running for these dates, or was analyzed for
# these dates in the last SW_REQ_RECENT_MINUTES minutes, gets no new row. Nothing is written on a page load or on "Refresh" (a Hex button is True only in the run its press starts).
# Starting the runs: with the project secret HEX_RUN_TOKEN set, the app starts up to SW_START_RUNS runs of the pipeline right away. Each run takes at most 3 workers
# (pipeline setting REQUEST_MAX_WORKERS_PER_RUN) and a run that finishes starts the next one while requests are waiting. Without the secret, or when Hex refuses the call,
# the requests wait for the next scheduled run (every 15 minutes). The token is never printed or stored.
import time, uuid
import hextoolkit

SW_REQ_TABLE = 'HEX_DATA.__WORKER_INVESTIGATION.REQUESTS'
SW_PIPELINE_PROJECT = '01a233cd-4b50-709a-9960-ab00a4bec040'      # the private pipeline
SW_REQ_RECENT_MINUTES = WIS_REQUEST_RECENT_MINUTES
SW_START_RUNS = WIS_RUN_MAX_PARALLEL             # runs started at once; the pipeline keeps at most this many of its own runs going after that
SW_RUN_WORKERS = WIS_RUN_MAX_WORKERS            # the pipeline's REQUEST_MAX_WORKERS_PER_RUN, to know how many runs a list needs

def _sw_req_lit(s):
    # SQL string literal; "{" is written as a unicode escape so Hex's Jinja pass never sees "{{" in a value
    return "'" + str(s).replace("\\", "\\\\").replace("'", "\\'").replace("{", "\\u007b") + "'"

def _sw_req_dispatch():
    """Start a run of the pipeline's published version now. True when Hex accepted it; never raises."""
    try:
        import requests as _sw_http
        _r = _sw_http.post('https://app.hex.tech/api/v1/projects/%s/runs' % SW_PIPELINE_PROJECT,
                           headers={'Authorization': 'Bearer ' + str(globals().get('HEX_RUN_TOKEN')).strip()}, json={}, timeout=20)
        return _r.status_code in (200, 201, 202)
    except Exception:
        return False

sw_request_days = SW_WINDOW_DAYS.get(sw_window, WIS_WINDOW_DEFAULT_DAYS)      # default 120 days (Ruben, 2026-12-10)
sw_request_msg = ''
if sw_request_btn:
    if not sw_has_ids:
        sw_request_msg = wi_t('bulk.msg.no_ids')
    elif not sw_all:
        sw_request_msg = wi_t('bulk.msg.none_found')
    else:
        try:
            _sw_who = str(hex_user_email or '').strip() or 'app user'
        except NameError:
            _sw_who = 'app user'
        _sw_batch = uuid.uuid4().hex
        _sw_from = "DATEADD('day', -%d, TO_DATE(SYSDATE()))" % (sw_request_days - 1)
        _sw_values = ' UNION ALL '.join("SELECT %s AS EUID, %s AS USER_ID, %d AS ORD" % (_sw_req_lit(r['euid']), _sw_req_lit(r['user_id']), i) for i, r in enumerate(sw_all))
        try:
            _sw_dc = hextoolkit.get_data_connection("Snowflake")
            # REQUESTED_AT follows the list order (a millisecond apart), so the pipeline takes the workers in the order shown.
            _sw_dc.query(
                "INSERT INTO %s (WORKER, EUID, USER_ID, REQUESTED_BY, REQUESTED_AT, WINDOW_START, WINDOW_END, BATCH_ID) "
                "SELECT v.EUID, v.EUID, v.USER_ID, %s, DATEADD('millisecond', v.ORD, SYSDATE()), %s, TO_DATE(SYSDATE()), %s FROM (%s) v "
                "WHERE NOT EXISTS (SELECT 1 FROM %s r WHERE COALESCE(r.EUID, UPPER(TRIM(r.WORKER))) = v.EUID "
                "AND COALESCE(r.WINDOW_START, DATEADD('day', -29, TO_DATE(SYSDATE()))) = %s AND COALESCE(r.WINDOW_END, TO_DATE(SYSDATE())) = TO_DATE(SYSDATE()) "
                "AND (r.STATUS IN ('pending', 'running') OR (r.STATUS = 'done' AND r.FINISHED_AT >= DATEADD('minute', -%d, SYSDATE()))))"
                % (SW_REQ_TABLE, _sw_req_lit(_sw_who), _sw_from, _sw_req_lit(_sw_batch), _sw_values, SW_REQ_TABLE, _sw_from, SW_REQ_RECENT_MINUTES))
            _sw_made = int(_sw_dc.query("SELECT COUNT(*) AS N FROM %s WHERE BATCH_ID = %s" % (SW_REQ_TABLE, _sw_req_lit(_sw_batch))).iloc[0, 0])
            if not _sw_made:
                sw_request_msg = wi_t('bulk.msg.nothing_new', recent=SW_REQ_RECENT_MINUTES)
            else:
                _sw_started = 0
                if str(globals().get('HEX_RUN_TOKEN') or '').strip():
                    for _sw_i in range(min(SW_START_RUNS, -(-_sw_made // SW_RUN_WORKERS))):
                        if _sw_i:
                            time.sleep(6)      # the second run starts a little later, so the two do not pick the same workers
                        _sw_started += 1 if _sw_req_dispatch() else 0
                if _sw_started:
                    try:
                        _sw_dc.query("UPDATE %s SET DISPATCHED_AT = SYSDATE() WHERE BATCH_ID = %s AND STATUS = 'pending'" % (SW_REQ_TABLE, _sw_req_lit(_sw_batch)))
                    except Exception:
                        pass
                sw_request_msg = wi_t('bulk.msg.made', n=_sw_made, started=_sw_started, skipped=len(sw_all) - _sw_made, recent=SW_REQ_RECENT_MINUTES)
        except Exception as _sw_e:
            sw_request_msg = wi_t('bulk.msg.write_failed', error=type(_sw_e).__name__)
# The status and data-version queries below name sw_tick, so they run after this cell, and again on every press of "Request analysis" or "Refresh":
# the value is the current time, so Hex's SQL result cache (up to 60 minutes) can never serve an old status.
sw_refreshed = bool(sw_refresh_btn)      # naming the button makes its press rerun this cell
sw_tick = int(time.time())
