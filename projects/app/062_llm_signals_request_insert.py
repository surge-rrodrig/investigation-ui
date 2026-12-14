# Cell 62: LLM signals: request insert
# type CODE, cellId 43bdef5f-266d-450e-aaf3-4897d36a5ed0

# Request queue, app side (stage 11). Writes ONE row to REQUESTS when the "Request analysis" button was pressed, and never on a page load or an ordinary rerun
# (a Hex run button is True only during the run its click triggers). The pipeline's scheduled runs pick the row up; nothing is analyzed here.
# One button (2026-12-09): while this worker has a request waiting or running for these dates, a press writes nothing and only re-reads the status; the same when these dates
# were analyzed in the last WI_REQ_RECENT_MINUTES minutes (a press meant as a check, made after the run ended, must not queue a second analysis).
# Starting the run (2026-12-09): with the project secret HEX_RUN_TOKEN set (a Hex API token that may run projects), the app starts a run of the pipeline right after writing
# the request and stamps REQUESTS.DISPATCHED_AT. Without the secret, or when Hex refuses the call, the request waits for the next scheduled run, as before.
# The token is never printed or stored.
# Refuses an empty or unknown worker, refuses a window with no completed work (Ruben, 2026-12-03), and does not add a second row while the same worker has a pending or running request for the same dates.
import re, time
import hextoolkit

WI_REQ_TABLE = 'HEX_DATA.__WORKER_INVESTIGATION.REQUESTS'
WI_REQ_DAYS = {wi_t('window.last_days', n=_wi_req_d): _wi_req_d for _wi_req_d in WIS_WINDOW_OPTIONS_DAYS}      # the choices come from the Settings component

WI_PIPELINE_PROJECT = '01a233cd-4b50-709a-9960-ab00a4bec040'      # the private pipeline
WI_REQ_RECENT_MINUTES = WIS_REQUEST_RECENT_MINUTES
wi_dispatch_on = bool(str(globals().get('HEX_RUN_TOKEN') or '').strip())

def _wi_req_dispatch():
    """Start a run of the pipeline's published version now. True when Hex accepted it; never raises."""
    try:
        import requests as _wi_req_http
        _r = _wi_req_http.post('https://app.hex.tech/api/v1/projects/%s/runs' % WI_PIPELINE_PROJECT,
                               headers={'Authorization': 'Bearer ' + str(globals().get('HEX_RUN_TOKEN')).strip()}, json={}, timeout=20)
        return _r.status_code in (200, 201, 202)
    except Exception:
        return False

def _wi_req_lit(s):
    # SQL string literal; "{" is written as a unicode escape so Hex's Jinja pass never sees "{{" in a value
    return "'" + str(s).replace("\\", "\\\\").replace("'", "\\'").replace("{", "\\u007b") + "'"

# The window in effect: the dropdown's choice when it is one of the windows offered for this worker, otherwise the longest window offered
# (the choice made for an earlier worker may not exist for this one; the default is 120 days, Ruben 2026-12-10); 120 when no window has any work.
_wi_req_offered = [WI_REQ_DAYS[v] for v in wi_window_options['value'].tolist() if v in WI_REQ_DAYS]
wi_request_days = WI_REQ_DAYS.get(wi_request_window)
if wi_request_days not in _wi_req_offered:
    wi_request_days = max(_wi_req_offered) if _wi_req_offered else WIS_WINDOW_DEFAULT_DAYS
wi_request_msg = ''
try:      # completed tasks in the chosen window, from the SQL cell "LLM signals: work in window"; None (request allowed) when it could not be read
    _wi_req_work = wi_work_window.iloc[0]['n%d' % wi_request_days]
    _wi_req_work = None if _wi_req_work != _wi_req_work else int(_wi_req_work)
except Exception:
    _wi_req_work = None
if wi_request_button:
    _wi_req_euid = (worker_euid or '').strip().upper()
    if not re.fullmatch(r'[A-Z0-9]{6,20}', _wi_req_euid):
        wi_request_msg = wi_t('request.msg.no_worker')
    elif _wi_req_work == 0:
        wi_request_msg = wi_t('request.msg.not_enough_work')      # the status line adds why: no completed work in this window
    else:
        try:
            _wi_req_who = str(hex_user_email or '').strip() or 'app user'
        except NameError:
            _wi_req_who = 'app user'
        _wi_req_dc = hextoolkit.get_data_connection("Snowflake")
        _wi_req_from = "DATEADD('day', -%d, TO_DATE(SYSDATE()))" % (wi_request_days - 1)
        _wi_req_same = ("(UPPER(WORKER) = %s OR UPPER(EUID) = %s) AND STATUS IN ('pending', 'running') AND COALESCE(WINDOW_START, %s) = %s AND COALESCE(WINDOW_END, TO_DATE(SYSDATE())) = TO_DATE(SYSDATE())"
                        % (_wi_req_lit(_wi_req_euid), _wi_req_lit(_wi_req_euid), "DATEADD('day', -29, TO_DATE(SYSDATE()))", _wi_req_from))
        try:
            _wi_req_open = int(_wi_req_dc.query("SELECT COUNT(*) AS N FROM %s WHERE %s" % (WI_REQ_TABLE, _wi_req_same)).iloc[0, 0])
            if _wi_req_open:
                pass      # waiting or running: the press only re-reads the status
            elif int(_wi_req_dc.query("SELECT COUNT(*) AS N FROM %s WHERE (UPPER(WORKER) = %s OR UPPER(EUID) = %s) AND STATUS = 'done' AND FINISHED_AT >= DATEADD('minute', -%d, SYSDATE()) "
                                      "AND WINDOW_START = %s AND WINDOW_END = TO_DATE(SYSDATE())" % (WI_REQ_TABLE, _wi_req_lit(_wi_req_euid), _wi_req_lit(_wi_req_euid), WI_REQ_RECENT_MINUTES, _wi_req_from)).iloc[0, 0]):
                wi_request_msg = wi_t('request.msg.just_analyzed', n=WI_REQ_RECENT_MINUTES)
            else:
                _wi_req_dc.query("INSERT INTO %s (WORKER, REQUESTED_BY, WINDOW_START, WINDOW_END) SELECT %s, %s, %s, TO_DATE(SYSDATE()) WHERE NOT EXISTS (SELECT 1 FROM %s WHERE %s)"
                                 % (WI_REQ_TABLE, _wi_req_lit(_wi_req_euid), _wi_req_lit(_wi_req_who), _wi_req_from, WI_REQ_TABLE, _wi_req_same))
                wi_request_msg = wi_t('request.msg.made')
                if wi_dispatch_on and _wi_req_dispatch():
                    wi_request_msg = wi_t('request.msg.started')
                    try:
                        _wi_req_dc.query("UPDATE %s SET DISPATCHED_AT = SYSDATE() WHERE %s" % (WI_REQ_TABLE, _wi_req_same))
                    except Exception:
                        pass      # the stamp only sharpens the ETA
        except Exception as _wi_req_e:
            wi_request_msg = wi_t('request.msg.write_failed', error=type(_wi_req_e).__name__)
# The status query below names wi_request_tick, so it always runs after this cell. The value is the current time, so the query text differs on every run
# and Hex's SQL result cache (up to 60 minutes) can never serve an old request status.
wi_request_tick = int(time.time())
