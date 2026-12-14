# Cell 38: Request queue: finish
# type CODE, cellId 47ab22ab-0979-4da5-8234-662124732e1c
# app tab: Tab 1

# Request queue: finish. Marks the requests this run claimed as done (with notes), and (re)creates the COVERAGE view the app reads.
# It depends on the last pipeline cell (wi_done_views_b), so it only runs when every step before it completed; a request whose run died stays 'running'
# and is retried once by a later run (see Settings: REQUEST_STALE_MINUTES), then marked 'failed'.
# COVERAGE: one row per analysed worker. A run REPLACES the worker's window (it does not extend it): the covered span is the window of the worker's last run,
# and it ends at the analysis time when the window end was still in the future (work done later that day is not covered).
# EVIDENCE_T (2026-12-08): a table copy of the EVIDENCE view, which the app reads instead of the view (the view takes 10 to 14 s to compile on every read; every
# table it reads is written by this pipeline, so the copy is exact as of the run). Replaced whole (in one statement; rows of workers another run is rebuilding are carried over), then EVIDENCE_T_STAMP (one row) is replaced: the app uses the
# stamp as its cache key, so its queries read again only after a run has written. Called here before the requests are marked done, and by the last cell of the run.
EVIDENCE_BUSY_MINUTES = WIS_EVIDENCE_BUSY_MINUTES   # see wi_evidence_table_refresh: runs can overlap since the app starts runs itself (2026-12-09)
def wi_evidence_table_refresh(step):
    import time as _et_time
    _et_t0 = _et_time.time()
    try:
        # Workers another run is rebuilding right now (a request running under another run, or analyzed by another run in the last EVIDENCE_BUSY_MINUTES minutes: its Datadog steps
        # may still be writing). Their rows in the view can be half-built, so the copy keeps the rows it already has for them; that run's own copy brings the new ones.
        _et_busy = [r['EUID'] for r in wi_rq_rows(
            "SELECT EUID FROM %s.REQUESTS WHERE STATUS = 'running' AND COALESCE(RUN_ID, '') <> %s AND EUID IS NOT NULL "
            "UNION SELECT EUID FROM %s.WORKERS_ANALYSED WHERE COALESCE(LAST_RUN_ID, '') <> %s AND LAST_RUN_AT >= DATEADD('minute', -%d, SYSDATE()) AND EUID IS NOT NULL"
            % (WI_RQ_S, wi_rq_lit(RUN_ID), WI_RQ_S, wi_rq_lit(RUN_ID), EVIDENCE_BUSY_MINUTES))]
        _et_kept = False
        if _et_busy:
            try:      # only when the copy has the view's exact columns; otherwise (or on any error) the plain whole copy below
                _et_cols = [[str(x).upper() for x in wi_rq_dc.query("SELECT * FROM %s.%s WHERE FALSE" % (WI_RQ_S, t)).columns] for t in ('EVIDENCE', 'EVIDENCE_T')]
                if _et_cols[0] == _et_cols[1]:
                    _et_in = ", ".join(wi_rq_lit(e) for e in _et_busy)
                    wi_rq_dc.query("CREATE OR REPLACE TABLE %s.EVIDENCE_T AS SELECT * FROM %s.EVIDENCE WHERE COALESCE(EUID, '') NOT IN (%s) UNION ALL SELECT * FROM %s.EVIDENCE_T WHERE EUID IN (%s)"
                                   % (WI_RQ_S, WI_RQ_S, _et_in, WI_RQ_S, _et_in))
                    _et_kept = True
                    print('EVIDENCE_T: kept the existing rows of %d worker(s) another run is rebuilding' % len(_et_busy))
            except Exception as _et_e2:
                print('EVIDENCE_T: keeping rows failed, whole copy instead: %s' % repr(_et_e2)[:300])
        if not _et_kept:
            wi_rq_dc.query("CREATE OR REPLACE TABLE %s.EVIDENCE_T AS SELECT * FROM %s.EVIDENCE" % (WI_RQ_S, WI_RQ_S))
        wi_rq_dc.query("CREATE OR REPLACE TABLE %s.EVIDENCE_T_STAMP AS SELECT SYSDATE() AS REFRESHED_AT, %s AS RUN_ID, %s AS STEP" % (WI_RQ_S, wi_rq_lit(RUN_ID), wi_rq_lit(step)))
        print('EVIDENCE_T refreshed (%s): %s rows, %.0f s' % (step, wi_rq_rows("SELECT COUNT(*) AS N FROM %s.EVIDENCE_T" % WI_RQ_S)[0]['N'], _et_time.time() - _et_t0))
        return True
    except Exception as _et_e:
        print('EVIDENCE_T NOT refreshed (%s): %s' % (step, repr(_et_e)[:300]))
        return False
def wi_chain_next():
    """Starts the next run of this project when people's requests are still waiting (2026-12-10: a run takes at most REQUEST_MAX_WORKERS_PER_RUN workers, and a bulk list can be long).
    Nothing is started without the project secret HEX_RUN_TOKEN, or while REQUEST_MAX_PARALLEL_RUNS other runs are analyzing; the requests then wait for a run that finishes later
    or for the next scheduled run. The token is never printed. Never raises."""
    try:
        _ch_hot = wi_rq_lit(HOT_REQUESTED_BY)
        _ch_left = int(wi_rq_rows("SELECT COUNT(*) AS N FROM %s.REQUESTS WHERE STATUS = 'pending' AND COALESCE(REQUESTED_BY, '') <> %s" % (WI_RQ_S, _ch_hot))[0]['N'])
        _ch_other = int(wi_rq_rows("SELECT COUNT(DISTINCT RUN_ID) AS N FROM %s.REQUESTS WHERE STATUS = 'running' AND COALESCE(RUN_ID, '') <> %s AND STARTED_AT >= DATEADD('minute', -%d, SYSDATE())"
                                   % (WI_RQ_S, wi_rq_lit(RUN_ID), int(REQUEST_STALE_MINUTES)))[0]['N'])
        _ch_token = str(globals().get('HEX_RUN_TOKEN') or '').strip()
        if not _ch_left:
            print('next run: not needed, no request of a person is waiting')
        elif _ch_other >= int(REQUEST_MAX_PARALLEL_RUNS):
            print('next run: not started, %d other runs are analyzing (%d requests wait for them to finish)' % (_ch_other, _ch_left))
        elif not _ch_token:
            print('next run: not started, the project secret HEX_RUN_TOKEN is not set (%d requests wait for the next scheduled run)' % _ch_left)
        else:
            import requests as _ch_http
            _ch_r = _ch_http.post('https://app.hex.tech/api/v1/projects/%s/runs' % WI_PIPELINE_PROJECT, headers={'Authorization': 'Bearer ' + _ch_token}, json={}, timeout=20)
            _ch_ok = _ch_r.status_code in (200, 201, 202)
            if _ch_ok:
                wi_rq_dc.query("UPDATE %s.REQUESTS SET DISPATCHED_AT = SYSDATE() WHERE STATUS = 'pending' AND DISPATCHED_AT IS NULL AND COALESCE(REQUESTED_BY, '') <> %s" % (WI_RQ_S, _ch_hot))
            print('next run: %s (%d requests waiting, %d other runs analyzing)' % ('started' if _ch_ok else 'Hex refused the call, status %s' % _ch_r.status_code, _ch_left, _ch_other))
    except Exception as _ch_e:
        print('next run: not started (%s)' % type(_ch_e).__name__)
wi_rq_dc.query("""
CREATE OR REPLACE VIEW %s.COVERAGE AS
SELECT w.EUID, w.USER_ID,
  w.WINDOW_START AS COVERED_FROM,
  LEAST(w.WINDOW_END, w.LAST_RUN_AT) AS COVERED_TO,
  TO_DATE(w.WINDOW_START) AS COVERED_FROM_DATE,
  TO_DATE(DATEADD('second', -1, w.WINDOW_END)) AS COVERED_TO_DATE,
  (w.LAST_RUN_AT < w.WINDOW_END) AS LAST_DAY_PARTIAL,
  w.LAST_RUN_AT AS ANALYZED_AT, w.LAST_RUN_ID AS RUN_ID,
  DATEDIFF('day', TO_DATE(DATEADD('second', -1, w.WINDOW_END)), TO_DATE(SYSDATE())) AS DAYS_SINCE_COVERED_TO,
  COALESCE(s.N, 0) AS TASKS_IN_SCOPE
FROM %s.WORKERS_ANALYSED w
LEFT JOIN (SELECT EUID, COUNT(*) AS N FROM %s.RESP_SCOPE GROUP BY EUID) s ON s.EUID = w.EUID
""" % (WI_RQ_S, WI_RQ_S, WI_RQ_S))
if WI_IDLE:
    print('idle run: no request was pending, nothing was analysed')
else:
    _rq_dep = wi_done_views_b      # runs after the views cell, and only if it completed
    wi_evidence_table_refresh('before requests are marked done')      # so the app has the evidence when the status turns to done
    if WI_CAP['hit'] and not any('daily spend cap' in n for n in WI_RUN_NOTES):
        WI_RUN_NOTES.append('inference stopped during the run: daily spend cap reached ($%.2f)' % float(DAILY_SPEND_CAP_USD))
    if not RUN_INFERENCE_SETTING:
        WI_RUN_NOTES.append('inference was switched off for this run')
    if WI_RUN_MODE == 'requests':
        _rq_note = '; '.join(WI_RUN_NOTES)
        _rq_n = {r['EUID']: int(r['N']) for r in wi_rq_rows("SELECT EUID, COUNT(*) AS N FROM %s.RESP_SCOPE GROUP BY EUID" % WI_RQ_S)}
        for _rq_eu in sorted(set(r['EUID'] for r in WI_REQUESTS)):
            wi_rq_dc.query("UPDATE %s.REQUESTS SET STATUS = 'done', FINISHED_AT = SYSDATE(), NOTE = %s WHERE RUN_ID = %s AND STATUS = 'running' AND EUID = %s" % (
                WI_RQ_S, wi_rq_lit('%d tasks in scope%s' % (_rq_n.get(_rq_eu, 0), ('; ' + _rq_note) if _rq_note else '')), wi_rq_lit(RUN_ID), wi_rq_lit(_rq_eu)))
        print('requests done:', wi_rq_rows("SELECT REQUEST_ID, EUID, STATUS, NOTE FROM %s.REQUESTS WHERE RUN_ID = %s" % (WI_RQ_S, wi_rq_lit(RUN_ID))))
        wi_chain_next()
    print('run mode %s finished; spend today (UTC) $%.4f' % (WI_RUN_MODE, wi_spent_today()))
wi_done_queue = RUN_ID
