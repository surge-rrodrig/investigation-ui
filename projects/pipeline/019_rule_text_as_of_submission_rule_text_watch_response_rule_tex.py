# Cell 19: Rule text as of submission: RULE_TEXT_WATCH, RESPONSE_RULE_TEXT
# type CODE, cellId 764560b6-1d4d-4833-9737-69137a9680d5

if WI_IDLE:
    print('idle run (no pending request): cell skipped')
else:
    _wi_dep_wi_done_rulewatch = wi_done_templates  # runs after the previous step (Hex may otherwise reorder independent cells)
    # RULE TEXT AS OF SUBMISSION (parity item 3). The method judges the rule as of submission. PROJECT_VERSIONS history is used ONLY for projects whose instructions or fields text
    # changed inside the review window (WINDOW_DAYS): for every other project the current text is the text at submission and nothing more is built. Detected here, per project:
    #   RULE_TEXT_WATCH         one row per (worker, project): changes in the window, and how many responses were submitted before a later change
    #   RESPONSE_RULE_TEXT      one row per response: the sha of the (instructions, fields text) in force when it was submitted, and whether that differs from the current text
    #   RULE_TEXT_VERSION       the distinct texts in use (sha, sizes, source); full text is kept in memory only (WI_RULE_VERSIONS) for the field-context step
    # Item texts: ITEM_VERSIONS stops in 2025-05 and PROJECT_VERSIONS holds no item events for these projects, so a change to an item's text inside the window cannot be detected;
    # the field-context step reads the current item texts (limit recorded in the printout below). ITEMS.UPDATED_AT is not used (bulk-touched: 459 of 458 items on one project).
    import html as rw_html
    RW_TAG, RW_WS = re.compile(r'<[^>]+>'), re.compile(r'\s+')
    def rw_norm(s):
        if not isinstance(s, str) or not s:
            return ''
        return RW_WS.sub(' ', rw_html.unescape(RW_TAG.sub(' ', s))).strip()

    WI_RULE_VERSIONS = {}      # (project_id, rule_text_sha) -> {'instr', 'ft', 'current', 'first_from'} ; consumed by the field-context step
    WI_RESPONSE_RULE = {}      # task_response_id -> (project_id, rule_text_sha)

    _rw_scope = wi_dc.query("SELECT TASK_RESPONSE_ID AS T, PROJECT_ID AS P, ANY_VALUE(PROJECT_NAME) AS N, ANY_VALUE(EUID) AS E, ANY_VALUE(RESPONSE_COMPLETED_AT) AS C FROM %s.RESP_SCOPE WHERE EUID IN (%s) GROUP BY 1, 2" % (WI_SCHEMA, WI_EU_LIST))
    _rw_projects = sorted(set(_rw_scope['P']))
    _rw_in = ', '.join(wi_sqlstr(p) for p in _rw_projects) or "''"
    _rw_cur = wi_dc.query("SELECT ID AS P, COALESCE(INSTRUCTIONS, '') AS I, COALESCE(FIELDS_TEXT, '') AS F FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.PROJECTS WHERE ID IN (%s)" % _rw_in)
    _rw_cur = {r['P']: (rw_norm(r['I']), rw_norm(r['F'])) for _, r in _rw_cur.iterrows()}
    # changes inside the window (counts only; text is fetched below for the projects that need it)
    _rw_chg = wi_dc.query(
        ("SELECT pv.ITEM_ID AS P, COUNT(*) AS N, COUNT_IF(pv.OBJECT_CHANGES:instructions IS NOT NULL) AS NI, COUNT_IF(pv.OBJECT_CHANGES:fields_text IS NOT NULL) AS NF, MIN(pv.CREATED_AT) AS FIRST_AT, MAX(pv.CREATED_AT) AS LAST_AT "
         "FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.PROJECT_VERSIONS pv WHERE pv.ITEM_TYPE = 'Project' AND pv.ITEM_ID IN (%s) AND pv.CREATED_AT >= DATEADD('day', -%d, CURRENT_TIMESTAMP()) "
         "AND pv.CREATED_AT < __END__ AND (pv.OBJECT_CHANGES:instructions IS NOT NULL OR pv.OBJECT_CHANGES:fields_text IS NOT NULL) AND NOT COALESCE(pv._FIVETRAN_DELETED, FALSE) GROUP BY 1" % (_rw_in, int(WINDOW_DAYS))).replace('__END__', WI_END_SQL))
    _rw_chg = {r['P']: r for _, r in _rw_chg.iterrows()}
    # for each response submitted before a later change: the text BEFORE the earliest later change (that is the text in force at submission)
    _rw_asof = {}
    if _rw_chg:
        _rw_ids = ', '.join(wi_sqlstr(t) for t, p in zip(_rw_scope['T'], _rw_scope['P']) if p in _rw_chg)
        _q = ("WITH r AS (SELECT TASK_RESPONSE_ID, PROJECT_ID, RESPONSE_COMPLETED_AT FROM %s.RESP_SCOPE WHERE TASK_RESPONSE_ID IN (%s)), "
              "pv AS (SELECT pv.ITEM_ID AS PROJECT_ID, pv.ID AS VID, pv.CREATED_AT, pv.OBJECT_CHANGES FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.PROJECT_VERSIONS pv WHERE pv.ITEM_TYPE = 'Project' AND pv.ITEM_ID IN (%s) "
              "AND pv.CREATED_AT >= DATEADD('day', -%d, CURRENT_TIMESTAMP()) AND NOT COALESCE(pv._FIVETRAN_DELETED, FALSE)), "
              "ci AS (SELECT r.TASK_RESPONSE_ID, pv.OBJECT_CHANGES:instructions[0]::string AS TXT, pv.CREATED_AT AS CHANGED_AT FROM r JOIN pv ON pv.PROJECT_ID = r.PROJECT_ID AND pv.CREATED_AT > r.RESPONSE_COMPLETED_AT "
              "WHERE pv.OBJECT_CHANGES:instructions IS NOT NULL QUALIFY ROW_NUMBER() OVER (PARTITION BY r.TASK_RESPONSE_ID ORDER BY pv.CREATED_AT) = 1), "
              "cf AS (SELECT r.TASK_RESPONSE_ID, pv.OBJECT_CHANGES:fields_text[0]::string AS TXT, pv.CREATED_AT AS CHANGED_AT FROM r JOIN pv ON pv.PROJECT_ID = r.PROJECT_ID AND pv.CREATED_AT > r.RESPONSE_COMPLETED_AT "
              "WHERE pv.OBJECT_CHANGES:fields_text IS NOT NULL QUALIFY ROW_NUMBER() OVER (PARTITION BY r.TASK_RESPONSE_ID ORDER BY pv.CREATED_AT) = 1) "
              "SELECT r.TASK_RESPONSE_ID AS T, ci.TXT AS I, ci.CHANGED_AT AS IA, (ci.TASK_RESPONSE_ID IS NOT NULL) AS HAS_I, cf.TXT AS F, cf.CHANGED_AT AS FA, (cf.TASK_RESPONSE_ID IS NOT NULL) AS HAS_F "
              "FROM r LEFT JOIN ci ON ci.TASK_RESPONSE_ID = r.TASK_RESPONSE_ID LEFT JOIN cf ON cf.TASK_RESPONSE_ID = r.TASK_RESPONSE_ID" % (WI_SCHEMA, _rw_ids or "''", _rw_in, int(WINDOW_DAYS)))
        for _, r in wi_dc.query(_q).iterrows():
            _rw_asof[r['T']] = r

    _rw_rows_resp, _rw_versions, _rw_watch = [], {}, []
    for _, r in _rw_scope.iterrows():
        cur_i, cur_f = _rw_cur.get(r['P'], ('', ''))
        a = _rw_asof.get(r['T'])
        i_txt = rw_norm(a['I']) if (a is not None and bool(a['HAS_I'])) else cur_i
        f_txt = rw_norm(a['F']) if (a is not None and bool(a['HAS_F'])) else cur_f
        sha = hashlib.sha256(json.dumps([i_txt, f_txt]).encode('utf-8')).hexdigest()
        differs = (i_txt != cur_i) or (f_txt != cur_f)
        WI_RESPONSE_RULE[r['T']] = (r['P'], sha)
        key = (r['P'], sha)
        if key not in WI_RULE_VERSIONS:
            WI_RULE_VERSIONS[key] = {'instr': i_txt, 'ft': f_txt, 'current': not differs}
        elif not differs:
            WI_RULE_VERSIONS[key]['current'] = True
        _rw_rows_resp.append({'eu': r['E'], 't': r['T'], 'p': r['P'], 'sha': sha, 'ichars': len(i_txt), 'fchars': len(f_txt), 'differs': bool(differs),
                              'changed': r['P'] in _rw_chg, 'completed': str(r['C'])})
    for p in _rw_projects:
        rs_ = [x for x in _rw_rows_resp if x['p'] == p]
        c = _rw_chg.get(p)
        nm = _rw_scope[_rw_scope['P'] == p].iloc[0]['N']
        _rw_watch.append({'eu': ','.join(sorted(set(x['eu'] for x in rs_))), 'p': p, 'name': nm, 'changed': c is not None, 'n_changes': int(c['N']) if c is not None else 0,
                          'n_instr': int(c['NI']) if c is not None else 0, 'n_ft': int(c['NF']) if c is not None else 0,
                          'first': str(c['FIRST_AT']) if c is not None else None, 'last': str(c['LAST_AT']) if c is not None else None,
                          'resp': len(rs_), 'resp_before_change': sum(1 for x in rs_ if x['differs'])})
    for (p, sha), v in WI_RULE_VERSIONS.items():
        _rw_versions[(p, sha)] = {'p': p, 'sha': sha, 'ichars': len(v['instr']), 'fchars': len(v['ft']), 'source': 'current' if v['current'] else 'PROJECT_VERSIONS (text before the next change)'}

    wi_dc.query("CREATE TABLE IF NOT EXISTS %s.RULE_TEXT_WATCH (EUID STRING, PROJECT_ID STRING, PROJECT_NAME STRING, CHANGED_IN_WINDOW BOOLEAN, CHANGES_IN_WINDOW NUMBER, INSTRUCTION_CHANGES NUMBER, FIELDS_TEXT_CHANGES NUMBER, FIRST_CHANGE_AT TIMESTAMP_NTZ, LAST_CHANGE_AT TIMESTAMP_NTZ, RESPONSES NUMBER, RESPONSES_SUBMITTED_BEFORE_A_CHANGE NUMBER, WINDOW_DAYS NUMBER, RUN_ID STRING)" % WI_SCHEMA)
    wi_dc.query("CREATE TABLE IF NOT EXISTS %s.RESPONSE_RULE_TEXT (EUID STRING, TASK_RESPONSE_ID STRING, PROJECT_ID STRING, RULE_TEXT_SHA256 STRING, INSTRUCTIONS_CHARS NUMBER, FIELDS_TEXT_CHARS NUMBER, ASOF_DIFFERS_FROM_CURRENT BOOLEAN, PROJECT_CHANGED_IN_WINDOW BOOLEAN, COMPLETED_AT TIMESTAMP_NTZ, RUN_ID STRING)" % WI_SCHEMA)
    wi_dc.query("CREATE TABLE IF NOT EXISTS %s.RULE_TEXT_VERSION (PROJECT_ID STRING, RULE_TEXT_SHA256 STRING, INSTRUCTIONS_CHARS NUMBER, FIELDS_TEXT_CHARS NUMBER, SOURCE STRING, RUN_ID STRING)" % WI_SCHEMA)
    wi_dc.query("DELETE FROM %s.RULE_TEXT_WATCH WHERE EUID IN (%s)" % (WI_SCHEMA, WI_EU_LIST))
    wi_dc.query("DELETE FROM %s.RESPONSE_RULE_TEXT WHERE EUID IN (%s)" % (WI_SCHEMA, WI_EU_LIST))
    wi_insert_json('RULE_TEXT_WATCH', 'EUID, PROJECT_ID, PROJECT_NAME, CHANGED_IN_WINDOW, CHANGES_IN_WINDOW, INSTRUCTION_CHANGES, FIELDS_TEXT_CHANGES, FIRST_CHANGE_AT, LAST_CHANGE_AT, RESPONSES, RESPONSES_SUBMITTED_BEFORE_A_CHANGE, WINDOW_DAYS, RUN_ID',
        "f.value:eu::string, f.value:p::string, f.value:name::string, f.value:changed::boolean, f.value:n_changes::number, f.value:n_instr::number, f.value:n_ft::number, f.value:first::timestamp_ntz, f.value:last::timestamp_ntz, f.value:resp::number, f.value:resp_before_change::number, %d, %s" % (int(WINDOW_DAYS), wi_sqlstr(RUN_ID)), _rw_watch)
    wi_insert_json('RESPONSE_RULE_TEXT', 'EUID, TASK_RESPONSE_ID, PROJECT_ID, RULE_TEXT_SHA256, INSTRUCTIONS_CHARS, FIELDS_TEXT_CHARS, ASOF_DIFFERS_FROM_CURRENT, PROJECT_CHANGED_IN_WINDOW, COMPLETED_AT, RUN_ID',
        "f.value:eu::string, f.value:t::string, f.value:p::string, f.value:sha::string, f.value:ichars::number, f.value:fchars::number, f.value:differs::boolean, f.value:changed::boolean, f.value:completed::timestamp_ntz, %s" % wi_sqlstr(RUN_ID), _rw_rows_resp)
    for v in _rw_versions.values():
        wi_dc.query("DELETE FROM %s.RULE_TEXT_VERSION WHERE PROJECT_ID = %s AND RULE_TEXT_SHA256 = %s" % (WI_SCHEMA, wi_sqlstr(v['p']), wi_sqlstr(v['sha'])))
    wi_insert_json('RULE_TEXT_VERSION', 'PROJECT_ID, RULE_TEXT_SHA256, INSTRUCTIONS_CHARS, FIELDS_TEXT_CHARS, SOURCE, RUN_ID',
        "f.value:p::string, f.value:sha::string, f.value:ichars::number, f.value:fchars::number, f.value:source::string, %s" % wi_sqlstr(RUN_ID), list(_rw_versions.values()))

    _rw_changed = [w for w in _rw_watch if w['changed']]
    if not _rw_changed:
        print('No project in scope (%d projects) changed its instructions or fields text inside the %d-day window: the current text is the text at submission for every response; no history was read.' % (len(_rw_projects), int(WINDOW_DAYS)))
    else:
        print('%d of %d projects in scope changed instructions or fields text inside the %d-day window: %s' % (len(_rw_changed), len(_rw_projects), int(WINDOW_DAYS),
              '; '.join('%s (%d changes, %d of %d responses submitted before a later change)' % (w['name'][:40], w['n_changes'], w['resp_before_change'], w['resp']) for w in _rw_changed)))
        print('responses whose as-of text differs from the current text:', sum(1 for x in _rw_rows_resp if x['differs']), '; distinct rule texts in use:', len(WI_RULE_VERSIONS))
    print('limit: item-text changes inside the window are not detectable (ITEM_VERSIONS is stale, PROJECT_VERSIONS has no item events here); item texts are read as of now.')
    wi_mark('Rule text as of submission: RULE_TEXT_WATCH, RESPONSE_RULE_TEXT')
    wi_done_rulewatch = RUN_ID
