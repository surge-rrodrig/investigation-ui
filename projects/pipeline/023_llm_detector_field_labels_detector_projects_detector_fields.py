# Cell 23: LLM detector field labels: DETECTOR_PROJECTS, DETECTOR_FIELDS
# type CODE, cellId 9decd80f-4780-4954-8c3d-629bf1d91a63

if WI_IDLE:
    print('idle run (no pending request): cell skipped')
else:
    _wi_dep_wi_done_detector = wi_done_migrate  # runs after the previous step (Hex may otherwise reorder independent cells)
    # LLM detector field labels (mirror). The "LLM detector tools" project classifies every project's fields; its labels are the preferred source of field rules (Ruben, 2026-12-03).
    # This cell asks the detector's field-labels endpoint for each project of THIS RUN's workers (Ruben, 2026-12-04: a worker's evidence stands on the labels as of their own analysis,
    # and a run should not grow with the number of workers analysed before) and mirrors the answer into DETECTOR_PROJECTS (one row per project: status, answer hash)
    # and DETECTOR_FIELDS (one row per field entry: kind, rule, helper use, model source, the reason, and the whole entry as F with stored.text cut to 400 characters).
    # No model inference happens here: the endpoint only returns labels the detector already holds. A project mirrored less than DETECTOR_REFRESH_HOURS ago is not asked again.
    # A 404 (unknown_project / not_classified) is mirrored as a project row with no fields. A request that fails 3 times changes nothing: the earlier mirror stays.
    # The endpoint needs the project secrets TEXT_SCORE_TOKEN_ID / TEXT_SCORE_TOKEN_SECRET (sent as Modal-Key / Modal-Secret; never printed or stored).
    wi_dc.query("CREATE TABLE IF NOT EXISTS %s.DETECTOR_PROJECTS (PROJECT_ID STRING, STATUS NUMBER, CODE STRING, PROJECT_NAME STRING, SOURCE STRING, ITEMS_FROM STRING, CHECKED_AT STRING, "
                "N_FIELDS NUMBER, ANSWER_SHA256 STRING, SECONDS FLOAT, FETCHED_AT TIMESTAMP_NTZ, RUN_ID STRING)" % WI_SCHEMA)
    wi_dc.query("CREATE TABLE IF NOT EXISTS %s.DETECTOR_FIELDS (PROJECT_ID STRING, ITEM_ID STRING, ENTRY STRING, LABEL STRING, KIND STRING, RULE STRING, HELPER_USE STRING, MODEL_SOURCE STRING, "
                "MIXED BOOLEAN, TAKES_DOCUMENTS BOOLEAN, COPIED_IN BOOLEAN, CLASSES_VERSION STRING, CLASSIFIED_AT STRING, LABEL_MODEL STRING, REASON STRING, F VARIANT, FETCHED_AT TIMESTAMP_NTZ, RUN_ID STRING)" % WI_SCHEMA)

    WI_DETECTOR = {}          # project id -> {'status', 'code', 'sha', 'fields': {item id: {...}}}; only projects whose mirror is complete
    _dt_stats = {'projects': 0, 'fresh': 0, 'asked': 0, 'unchanged': 0, 'labelled': 0, 'no_labels': 0, 'failed': 0, 'first_failure': None, 'this_run': 0}
    if FIELD_RULE_SOURCE == 'detector':
        # Read scope: every analysed worker's projects, because the views read ONE field-rule version for everyone, so every worker in the tables needs rows under it.
        # Ask scope (_dt_run): only the projects of this run's workers. The other workers' projects are read from the mirror as it stood at their own last analysis.
        _dt_scope = wi_dc.query("SELECT DISTINCT PROJECT_ID AS PID FROM %s.RESP_SCOPE UNION SELECT DISTINCT PROJECT_ID FROM %s.EVENTS" % (WI_SCHEMA, WI_SCHEMA))
        _dt_pids = sorted(x for x in set(_dt_scope['PID']) if isinstance(x, str) and x)
        _dt_in = ', '.join(wi_sqlstr(x) for x in _dt_pids) or "''"
        _dt_fresh = set()
        if not FORCE_RERUN:
            _dt_fr = wi_dc.query("SELECT PROJECT_ID AS PID FROM %s.DETECTOR_PROJECTS WHERE PROJECT_ID IN (%s) AND STATUS IN (200, 404) AND FETCHED_AT >= DATEADD(hour, -%d, CURRENT_TIMESTAMP()::TIMESTAMP_NTZ)"
                                 % (WI_SCHEMA, _dt_in, int(DETECTOR_REFRESH_HOURS)))
            _dt_fresh = set(_dt_fr['PID'])
        _dt_run = set(wi_dc.query("SELECT DISTINCT PROJECT_ID AS PID FROM %s.RESP_SCOPE WHERE EUID IN (%s) UNION SELECT DISTINCT PROJECT_ID FROM %s.EVENTS WHERE EUID IN (%s)"
                                  % (WI_SCHEMA, WI_EU_LIST, WI_SCHEMA, WI_EU_LIST))['PID'])
        _dt_todo = [x for x in _dt_pids if x not in _dt_fresh and x in _dt_run]
        _dt_key, _dt_secret = globals().get('TEXT_SCORE_TOKEN_ID'), globals().get('TEXT_SCORE_TOKEN_SECRET')
        _dt_stats.update(projects=len(_dt_pids), fresh=len(_dt_fresh & set(_dt_pids)), this_run=len(_dt_run & set(_dt_pids)))

        def _dt_fetch(pid):
            t0, last = time.time(), None
            for k in range(3):
                try:
                    r = requests.get(DETECTOR_URL, params={'project_id': pid}, headers={'Modal-Key': _dt_key, 'Modal-Secret': _dt_secret}, timeout=240)
                    if r.status_code == 200:
                        return {'pid': pid, 'status': 200, 'doc': r.json(), 's': round(time.time() - t0, 2)}
                    if r.status_code == 404:
                        code = None
                        try:
                            j = r.json()
                            code = j.get('code') or ((j.get('detail') or {}).get('code') if isinstance(j.get('detail'), dict) else None)
                        except Exception:
                            pass
                        if code in ('unknown_project', 'not_classified'):      # any other 404 (a moved endpoint, say) is a failure, not an answer
                            return {'pid': pid, 'status': 404, 'code': code, 's': round(time.time() - t0, 2)}
                    last = 'http %d' % r.status_code
                except Exception as e:                # only the exception's class is kept: never its text
                    last = type(e).__name__
                time.sleep(2 + 3 * k)
            return {'pid': pid, 'status': None, 'error': last}

        def _dt_entry(f):
            f = dict(f)
            st = f.get('stored')
            if isinstance(st, dict) and isinstance(st.get('text'), str) and len(st['text']) > 400:
                st = dict(st)
                st['text'] = st['text'][:400]
                f['stored'] = st
            return f

        def _dt_sha(fields):
            sig = sorted([str(f.get('key')), f.get('kind'), f.get('rule'), f.get('helper_use'), f.get('model_source'), f.get('mixed')] for f in fields)
            return hashlib.sha256(json.dumps(sig, sort_keys=True, default=str).encode('utf-8')).hexdigest()

        if _dt_todo and not (_dt_key and _dt_secret):
            _dt_stats.update(failed=len(_dt_todo), first_failure='project secrets TEXT_SCORE_TOKEN_ID / TEXT_SCORE_TOKEN_SECRET are not set')
            _dt_got = []
        else:
            with ThreadPoolExecutor(max_workers=MAX_WORKERS) as _dt_ex:
                _dt_got = list(_dt_ex.map(_dt_fetch, _dt_todo))
        _dt_stats['asked'] = len(_dt_got)
        _dt_old = wi_dc.query("SELECT PROJECT_ID AS PID, STATUS AS ST, COALESCE(CODE, '') AS CODE, COALESCE(ANSWER_SHA256, '') AS H, N_FIELDS AS N FROM %s.DETECTOR_PROJECTS WHERE PROJECT_ID IN (%s)" % (WI_SCHEMA, _dt_in))
        _dt_old = {r['PID']: (int(r['ST']), r['CODE'], r['H'], int(r['N'] or 0)) for _, r in _dt_old.iterrows()}
        _dt_same = []          # projects whose answer is unchanged: only FETCHED_AT moves, nothing is rewritten
        for _dt_r in _dt_got:
            if _dt_r['status'] is None:
                _dt_stats['failed'] += 1
                _dt_stats['first_failure'] = _dt_stats['first_failure'] or _dt_r.get('error')
                continue
            _dt_pid = _dt_r['pid']
            _dt_doc = _dt_r.get('doc') or {}
            _dt_fields = [_dt_entry(f) for f in (_dt_doc.get('fields') or []) if isinstance(f, dict) and f.get('key') is not None]
            if _dt_old.get(_dt_pid) == (_dt_r['status'], _dt_r.get('code') or '', _dt_sha(_dt_fields) if _dt_r['status'] == 200 else '', len(_dt_fields)):
                _dt_same.append(_dt_pid)
                continue
            for _dt_t in ('DETECTOR_PROJECTS', 'DETECTOR_FIELDS'):     # the project row goes back last, so a half-written mirror is never read as complete
                wi_dc.query("DELETE FROM %s.%s WHERE PROJECT_ID = %s" % (WI_SCHEMA, _dt_t, wi_sqlstr(_dt_pid)))
            _dt_chunk, _dt_size = [], 0
            for _dt_f in _dt_fields + [None]:
                _dt_one = None if _dt_f is None else json.dumps({'f': _dt_f}, default=str)
                if _dt_chunk and (_dt_f is None or _dt_size + len(_dt_one) > 300000):
                    wi_dc.query(
                        "INSERT INTO %s.DETECTOR_FIELDS (PROJECT_ID, ITEM_ID, ENTRY, LABEL, KIND, RULE, HELPER_USE, MODEL_SOURCE, MIXED, TAKES_DOCUMENTS, COPIED_IN, CLASSES_VERSION, CLASSIFIED_AT, LABEL_MODEL, REASON, F, FETCHED_AT, RUN_ID) "
                        "SELECT %s, f.value:f:key::string, f.value:f:entry::string, f.value:f:label::string, f.value:f:kind::string, f.value:f:rule::string, f.value:f:helper_use::string, f.value:f:model_source::string, "
                        "f.value:f:mixed::boolean, f.value:f:takes_documents::boolean, f.value:f:copied_in::boolean, f.value:f:classes_version::string, f.value:f:classified_at::string, f.value:f:stored:model::string, "
                        "f.value:f:stored:reason::string, f.value:f, CURRENT_TIMESTAMP(), %s FROM TABLE(FLATTEN(PARSE_JSON(%s))) f"
                        % (WI_SCHEMA, wi_sqlstr(_dt_pid), wi_sqlstr(RUN_ID), wi_sqlstr('[' + ','.join(_dt_chunk) + ']')))
                    _dt_chunk, _dt_size = [], 0
                if _dt_one is not None:
                    _dt_chunk.append(_dt_one)
                    _dt_size += len(_dt_one)
            wi_insert_json('DETECTOR_PROJECTS', 'PROJECT_ID, STATUS, CODE, PROJECT_NAME, SOURCE, ITEMS_FROM, CHECKED_AT, N_FIELDS, ANSWER_SHA256, SECONDS, FETCHED_AT, RUN_ID',
                           "f.value:pid::string, f.value:status::number, f.value:code::string, f.value:name::string, f.value:source::string, f.value:items_from::string, f.value:checked_at::string, "
                           "f.value:n::number, f.value:sha::string, f.value:s::float, CURRENT_TIMESTAMP(), %s" % wi_sqlstr(RUN_ID),
                           [{'pid': _dt_pid, 'status': _dt_r['status'], 'code': _dt_r.get('code'), 'name': _dt_doc.get('project_name'), 'source': _dt_doc.get('source'),
                             'items_from': None if _dt_doc.get('items_from') is None else str(_dt_doc.get('items_from')), 'checked_at': None if _dt_doc.get('checked_at') is None else str(_dt_doc.get('checked_at')),
                             'n': len(_dt_fields), 'sha': _dt_sha(_dt_fields) if _dt_r['status'] == 200 else None, 's': _dt_r.get('s')}])

        if _dt_same:
            wi_dc.query("UPDATE %s.DETECTOR_PROJECTS SET FETCHED_AT = CURRENT_TIMESTAMP(), RUN_ID = %s WHERE PROJECT_ID IN (%s)" % (WI_SCHEMA, wi_sqlstr(RUN_ID), ', '.join(wi_sqlstr(x) for x in _dt_same)))
        _dt_stats['unchanged'] = len(_dt_same)
        # Read the mirror back (fresh and just-fetched projects alike). A project whose field rows do not match its N_FIELDS is left out, so it is treated as not fetched.
        _dt_p = wi_dc.query("SELECT p.PROJECT_ID AS PID, p.STATUS AS ST, p.CODE AS CODE, p.N_FIELDS AS N, p.ANSWER_SHA256 AS H, (SELECT COUNT(*) FROM %s.DETECTOR_FIELDS f WHERE f.PROJECT_ID = p.PROJECT_ID) AS HAVE "
                            "FROM %s.DETECTOR_PROJECTS p WHERE p.PROJECT_ID IN (%s)" % (WI_SCHEMA, WI_SCHEMA, _dt_in))
        _dt_f = wi_dc.query("SELECT PROJECT_ID AS PID, ITEM_ID AS IID, KIND AS KIND, RULE AS RULE, HELPER_USE AS HELPER, MODEL_SOURCE AS MS, LABEL_MODEL AS LM, COALESCE(COPIED_IN, FALSE) AS CI FROM %s.DETECTOR_FIELDS WHERE PROJECT_ID IN (%s)" % (WI_SCHEMA, _dt_in))
        _dt_str = lambda v: v if isinstance(v, str) and v else None
        for _, _dt_row in _dt_p.iterrows():
            if int(_dt_row['N'] or 0) == int(_dt_row['HAVE'] or 0):
                WI_DETECTOR[_dt_row['PID']] = {'status': int(_dt_row['ST']), 'code': _dt_str(_dt_row['CODE']), 'sha': _dt_str(_dt_row['H']), 'fields': {}}
        for _, _dt_row in _dt_f.iterrows():
            if _dt_row['PID'] in WI_DETECTOR:
                WI_DETECTOR[_dt_row['PID']]['fields'][_dt_row['IID']] = {'kind': _dt_str(_dt_row['KIND']), 'rule': _dt_str(_dt_row['RULE']), 'helper': _dt_str(_dt_row['HELPER']),
                                                                        'ms': _dt_str(_dt_row['MS']), 'model': _dt_str(_dt_row['LM']), 'copied_in': bool(_dt_row['CI'])}
        _dt_stats['labelled'] = sum(1 for v in WI_DETECTOR.values() if v['status'] == 200)
        _dt_stats['no_labels'] = sum(1 for v in WI_DETECTOR.values() if v['status'] == 404)
    wi_detector_run = pd.DataFrame([_dt_stats])
    print('FIELD_RULE_SOURCE =', FIELD_RULE_SOURCE, '|', _dt_stats)
    wi_mark('LLM detector field labels: DETECTOR_PROJECTS, DETECTOR_FIELDS')
    wi_done_detector = RUN_ID
