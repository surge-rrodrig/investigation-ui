# Cell 26: Field context with Jev: purpose and AI rule per field (and ledger row)
# type CODE, cellId 87d543f2-316e-4e11-89da-2ee586014a0a

if WI_IDLE:
    print('idle run (no pending request): cell skipped')
else:
    _wi_dep_wi_done_context = wi_done_detector  # runs after the previous step (Hex may otherwise reorder independent cells)
    # FIELD RULES. With FIELD_RULE_SOURCE = 'detector' (the default since 2026-12-03) nothing is asked here: each field's purpose comes from the LLM detector's mirrored label (see _fc_detector_one below)
    # and rows are stored under FIELD_RULE_VERSION (DETECTOR_VERSION). What follows describes FIELD_RULE_SOURCE = 'jev', the earlier behaviour, kept so the source can be switched back.
    # Field context via Jev (jev-v4). ONE request per (project, rule text version) answers two choice questions for every field it covers:
    #   purpose: what the field is for;  rule: whether the project's text allows AI/LLM use for that field.
    # The question's state is the instructions, the template's fields text AND every item's text (acknowledgment checkboxes and agreements can hold the rule: parity item 2),
    # as the project's text stood when the response was submitted (rule text version from the RULE TEXT AS OF SUBMISSION step, item 3).
    # Fields covered: every field that received a logged paste, and every deliverable field with delivered root text (so the root text can be nominated too: item 15).
    # Rule values (item 1): 'allowed' | 'disallowed_explicit' (the text says no) | 'disallowed_default' (the text is silent: the default is disallowed). Both disallowed values are
    # disallowed everywhere downstream; EFFECTIVE_RULE stays a two-valued allowed/disallowed for older readers.
    # Purpose (item 16): app-filled fields are decided from the template columns (TEMPLATE_FIELDS) and cost no question; Jev only guesses the rest. PURPOSE_SOURCE records which decided:
    # 'template' / 'jev' / 'jev_label_only' (project has no text at all: one label-only call per field). The cache key is the sha of the whole state, so each distinct text is asked once.
    if FORCE_RERUN:   # force rerun: clear this model + context prompt version's cached field context
        for _t in ('FIELD_PURPOSE', 'FIELD_CONTEXT'):
            wi_dc.query("DELETE FROM %s.%s WHERE MODEL = %s AND PROMPT_VERSION = %s" % (WI_SCHEMA, _t, wi_sqlstr(MODEL), wi_sqlstr(FIELD_RULE_VERSION)))
    FC_PURPOSES = ['ai_prompt', 'ai_output', 'worker_writing', 'reference_material', 'other']
    FC_PURPOSE_CRITERIA = {
        'ai_prompt': 'The worker writes a prompt, instruction or task for an AI model or agent in this field.',
        'ai_output': 'The field is for output produced by an AI model, agent or tool that the worker pastes or records (a model response, transcript, log).',
        'worker_writing': "The worker's own writing: answers, explanations, rationales, evaluations, feedback, grading guidance, rubrics.",
        'reference_material': 'Links, file names, ids, uploads, personal or profile details.',
        'other': 'None of the above.',
    }
    FC_RULE_CRITERIA = {
        'disallowed': 'The instructions or an item text (including an acknowledgment checkbox or agreement) say AI or LLM tools must not be used for this field, or for the task as a whole.',
        'allowed': 'The instructions or an item text explicitly permit AI or LLM tools for this field, or for the task.',
        'not_stated': 'Neither the instructions nor any item text say whether AI or LLM tools may be used for this field.',
    }
    FC_STRIP = "TRIM(REGEXP_REPLACE(REPLACE(REPLACE(REPLACE(REGEXP_REPLACE(COALESCE(%s, ''), '<[^>]+>', ' '), '&nbsp;', ' '), '&amp;', '&'), '&#39;', ''''), '[[:space:]]+', ' '))"
    _fc_eus = WI_EU_LIST
    _fc_rule_versions = dict(WI_RULE_VERSIONS)
    if FIELD_RULE_SOURCE == 'detector':   # every analysed worker; rule text versions of workers outside this run come from RESPONSE_RULE_TEXT (the text itself is not needed)
        _fc_w = wi_dc.query("SELECT DISTINCT EUID AS E FROM %s.RESP_SCOPE" % WI_SCHEMA)
        _fc_eus = ', '.join(wi_sqlstr(x) for x in sorted(set(_fc_w['E']))) or "''"
        _fc_rv = wi_dc.query("SELECT DISTINCT PROJECT_ID AS PID, RULE_TEXT_SHA256 AS H, COALESCE(ASOF_DIFFERS_FROM_CURRENT, FALSE) AS ASOF FROM %s.RESPONSE_RULE_TEXT WHERE RULE_TEXT_SHA256 IS NOT NULL" % WI_SCHEMA)
        for _, _fc_r in _fc_rv.iterrows():
            _fc_rule_versions.setdefault((_fc_r['PID'], _fc_r['H']), {'instr': '', 'ft': '', 'current': not bool(_fc_r['ASOF'])})
    _fc_eu = "e.EUID IN (%s)" % _fc_eus
    _fc_items = wi_dc.query(
        "WITH x AS (SELECT e.PROJECT_ID AS PID, e.DEST_ITEM_ID AS IID, e.DEST_ITEM_LABEL AS F FROM " + WI_SCHEMA + ".EVENTS e WHERE " + _fc_eu + " AND e.ACTION = 'pasted' AND e.DEST_ITEM_ID IS NOT NULL "
        "UNION SELECT rf.PROJECT_ID, rf.ITEM_ID, rf.ITEM_LABEL FROM " + WI_SCHEMA + ".ROOT_FIELD_TEXT rf JOIN " + WI_SCHEMA + ".TEMPLATE_FIELDS tf ON tf.PROJECT_ID = rf.PROJECT_ID AND tf.ITEM_ID = rf.ITEM_ID "
        "WHERE rf.EUID IN (" + _fc_eus + ") AND tf.IS_DELIVERABLE AND rf.ROOT_LEN >= 20) "
        "SELECT x.PID AS PID, x.IID AS IID, ANY_VALUE(p.NAME) AS PNAME, COALESCE(MAX(i.LABEL), MAX(x.F)) AS F, "
        "LEFT(TRIM(REGEXP_REPLACE(REGEXP_REPLACE(COALESCE(MAX(i.TEXT), ''), '<[^>]+>', ' '), '[[:space:]]+', ' ')), 600) AS Q, "
        "COALESCE(BOOLOR_AGG(tf.APP_FILLED), FALSE) AS APP_FILLED, COALESCE(MAX(tf.APP_FILLED_REASONS), '') AS REASONS, COALESCE(BOOLOR_AGG(tf.IS_DELIVERABLE), FALSE) AS DELIVERABLE "
        "FROM x LEFT JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.ITEMS i ON i.ID = x.IID LEFT JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.PROJECTS p ON p.ID = x.PID "
        "LEFT JOIN " + WI_SCHEMA + ".TEMPLATE_FIELDS tf ON tf.PROJECT_ID = x.PID AND tf.ITEM_ID = x.IID GROUP BY 1, 2")
    _fc_pids = sorted(set(_fc_items['PID']))
    _fc_in = ', '.join(wi_sqlstr(p) for p in _fc_pids) or "''"
    # every item's text per project (distinct label + text, stripped of markup, one item cut at ITEM_TEXT_MAX_CHARS, all together at ITEMS_SECTION_MAX_CHARS)
    _fc_it = wi_dc.query(
        "SELECT i.PROJECT_ID AS PID, COALESCE(i.LABEL, '') AS L, LEFT(" + (FC_STRIP % 'i.TEXT') + ", " + str(int(ITEM_TEXT_MAX_CHARS)) + ") AS T, MIN(i.\"ORDER\") AS O "
        "FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.ITEMS i WHERE i.PROJECT_ID IN (" + _fc_in + ") AND i.DELETED_AT IS NULL AND NOT COALESCE(i._FIVETRAN_DELETED, FALSE) "
        "AND NOT COALESCE(i.IS_COPY_PASTE_LOG, FALSE) AND COALESCE(i.TEXT, '') <> '' GROUP BY 1, 2, 3")
    _fc_it = _fc_it[_fc_it['T'].fillna('') != '']
    def _fc_items_section(pid):
        g = _fc_it[_fc_it['PID'] == pid].sort_values(['O', 'L', 'T'])
        lines, used, total, trunc = [], 0, 0, False
        for _, r in g.iterrows():
            ln = '- [%s] %s' % (r['L'], r['T'])
            total += len(ln) + 1
            if used + len(ln) + 1 <= ITEMS_SECTION_MAX_CHARS:
                lines.append(ln)
                used += len(ln) + 1
            else:
                trunc = True
        return '\n'.join(lines), len(g), total, used, trunc

    if RUN_INFERENCE:      # answers read from cut text (before rule text was asked in parts) are asked again in full
        wi_dc.query("DELETE FROM %s.FIELD_PURPOSE WHERE MODEL = %s AND PROMPT_VERSION = %s AND CONTEXT_SHA256 IN (SELECT CONTEXT_SHA256 FROM %s.FIELD_CONTEXT WHERE MODEL = %s AND PROMPT_VERSION = %s AND (COALESCE(TRUNCATED, FALSE) OR COALESCE(ITEM_TEXTS_TRUNCATED, FALSE)))"
                    % (WI_SCHEMA, wi_sqlstr(MODEL), wi_sqlstr(FIELD_RULE_VERSION), WI_SCHEMA, wi_sqlstr(MODEL), wi_sqlstr(FIELD_RULE_VERSION)))
        wi_dc.query("DELETE FROM %s.FIELD_CONTEXT WHERE MODEL = %s AND PROMPT_VERSION = %s AND (COALESCE(TRUNCATED, FALSE) OR COALESCE(ITEM_TEXTS_TRUNCATED, FALSE))" % (WI_SCHEMA, wi_sqlstr(MODEL), wi_sqlstr(FIELD_RULE_VERSION)))
    _fc_cached = wi_dc.query("SELECT PROJECT_ID AS PID, CONTEXT_SHA256 AS H FROM %s.FIELD_CONTEXT WHERE MODEL = %s AND PROMPT_VERSION = %s" % (WI_SCHEMA, wi_sqlstr(MODEL), wi_sqlstr(FIELD_RULE_VERSION)))
    _fc_cached = set(zip(_fc_cached['PID'], _fc_cached['H']))

    _fc_projects = []        # one entry per (project, rule text version)
    for _pid, _g in _fc_items.groupby('PID', sort=True):
        _g = _g.sort_values(['F', 'IID'])
        _name = _g.iloc[0]['PNAME'] or ''
        _items = [{'iid': r['IID'], 'f': r['F'] or '', 'q': (r['Q'] or '').strip(), 'app': bool(r['APP_FILLED']), 'reasons': r['REASONS'] or '', 'deliv': bool(r['DELIVERABLE'])} for _, r in _g.iterrows()]
        _sec, _n_it, _tot, _used, _trunc = _fc_items_section(_pid)
        _vers = [(sha, v) for (p, sha), v in _fc_rule_versions.items() if p == _pid]
        assert _vers or FIELD_RULE_SOURCE == 'detector', 'no rule text version for project %s (the rule-text step must run first)' % _pid
        for _sha_rule, _v in sorted(_vers, key=lambda t: t[0]):
            _sha = hashlib.sha256(json.dumps([_name, _v['instr'], _v['ft'], _sec, [(i['iid'], i['f'], i['q'], i['app']) for i in _items]], sort_keys=True).encode('utf-8')).hexdigest()
            _fc_projects.append({'pid': _pid, 'name': _name, 'instr': _v['instr'], 'ft': _v['ft'], 'sec': _sec, 'n_it': _n_it, 'it_total': _tot, 'it_used': _used, 'it_trunc': _trunc, 'items': _items,
                                 'rule_sha': _sha_rule, 'sha': _sha, 'asof': not _v['current']})
    # --- Field rules from the LLM detector's labels (FIELD_RULE_SOURCE = 'detector') ---
    # Mapping (DETECTOR_VERSION). A paste is excused (purpose 'ai_output') when the detector's kind is automation or pasted_by_design, or the entry carries a rule (review_only, llm_completion_run),
    # or it has no kind and a model source (structurally model output). Worker-written kinds map to 'worker_writing', worker_nonprose to 'reference_material'. A field the detector lists without a kind (not classified) or as 'unclear' gets NO row: no rule is claimed.
    # The rule is always the default (disallowed): helper use 'wording_permitted', and 'fills_field' on an edited_or_prefilled field, do NOT excuse a paste mark (Ruben, 2026-12-03);
    # the kind and helper use are written in RULE_BASIS so content tests can allow for permitted wording. A worker-written field the detector marks copied_in (the worker pastes their own text
    # back from another app, e.g. "paste your prompt as transcribed by Claude") maps to 'ai_prompt': a paste mark there is expected, so the evidence view drops it to tier 3 instead of a hit.
    FC_DETECTOR_MAPPING_REV = 3     # raise when the mapping below changes: it is part of the cache key, so every project is mapped again
    FC_DETECTOR_EXCUSED_KINDS = ('automation', 'pasted_by_design')
    FC_DETECTOR_WORKER_KINDS = ('worker_prose', 'worker_code', 'worker_model_voice', 'worker_disclosure', 'edited_or_prefilled')
    if FIELD_RULE_SOURCE == 'detector':
        for _fc_p in _fc_projects:      # the cache key is the detector's answer (not the rule text, which the detector does not read), so a relabel upstream is picked up
            _fc_d = WI_DETECTOR.get(_fc_p['pid']) or {}
            _fc_p['sha'] = hashlib.sha256(json.dumps(['detector', DETECTOR_VERSION, FC_DETECTOR_MAPPING_REV, _fc_p['pid'], _fc_p['rule_sha'], sorted((i['iid'], i['app']) for i in _fc_p['items']), _fc_d.get('status'), _fc_d.get('sha'),
                                                      [o for o in FIELD_PURPOSE_OVERRIDES if o['project_id'] == _fc_p['pid']]], sort_keys=True).encode('utf-8')).hexdigest()

    def _fc_override(pid, label):
        # TEMPORARY local overrides (Settings: FIELD_PURPOSE_OVERRIDES). Only ever applied where the detector says the worker writes the field, so an override cannot remove an excuse.
        for o in FIELD_PURPOSE_OVERRIDES:
            if o['project_id'] == pid and re.match(o['label_regex'], label or ''):
                return o
        return None

    if FIELD_PURPOSE_OVERRIDES:
        print('TEMPORARY FIELD_PURPOSE_OVERRIDES in force (%d): revisit when the LLM detector labels prompt fields upstream' % len(FIELD_PURPOSE_OVERRIDES))

    def _fc_detector_one(p):
        d = WI_DETECTOR.get(p['pid'])
        if d is None:
            return {'p': p, 'error': 'detector labels not fetched for this project', 'calls': 0}
        rows = []
        for it in p['items']:
            if it['app']:
                rows.append(_fc_row(it, 'ai_output', 1.0, None, 'not_asked', None, None, False, 'template', 'template', None, 0, 0, None))
                continue
            f = d['fields'].get(it['iid']) if d['status'] == 200 else None
            if f is None:               # no label for this field (or for the whole project): no row, so the views show it unclassified
                continue
            kind, helper, psrc = f['kind'], f['helper'], 'detector'
            if (not kind or kind == 'unclear') and not f['rule'] and not (f['ms'] and f['ms'] != 'not_model_output'):
                continue                # the detector lists the field but has not classified it (or could not): no rule is claimed, the views show it unclassified
            if kind in FC_DETECTOR_EXCUSED_KINDS or f['rule'] or (not kind and f['ms'] and f['ms'] != 'not_model_output'):
                purpose, pbasis = 'ai_output', 'detector: ' + (kind or 'model source %s' % f['ms']) + (', rule ' + f['rule'] if f['rule'] else '')
            elif _fc_override(p['pid'], it['f']) and (kind in FC_DETECTOR_WORKER_KINDS or kind == 'worker_nonprose'):
                _o = _fc_override(p['pid'], it['f'])
                purpose, pbasis, psrc = _o['purpose'], 'TEMPORARY OVERRIDE (%s): %s; detector: %s' % (_o['added'], _o['reason'], kind), 'override'
            elif f['copied_in'] and (kind in FC_DETECTOR_WORKER_KINDS or kind == 'worker_nonprose'):
                purpose, pbasis = 'ai_prompt', 'detector: %s, copied_in (the worker copies their own text in from another app by design)' % kind
            elif kind in FC_DETECTOR_WORKER_KINDS:
                purpose, pbasis = 'worker_writing', 'detector: ' + kind
            elif kind == 'worker_nonprose':
                purpose, pbasis = 'reference_material', 'detector: ' + kind
            else:                       # a kind this mapping does not know
                purpose, pbasis = 'other', 'detector: ' + str(kind)
            row = _fc_row(it, purpose, None, None, 'not_stated', None, None, False, psrc, pbasis, f['model'], 0, 0, None)
            if purpose != 'ai_output':
                row['basis'] = 'default (LLM detector: %s, helper use %s%s)' % (kind or 'no kind', helper or 'none',
                    {'wording_permitted': '; AI wording is permitted here, a paste mark still counts', 'fills_field': '; a helper fills this field and the worker edits it, a paste mark still counts'}.get(helper, ''))
            else:
                row['basis'] = 'not asked (LLM detector: paste excused)'
            rows.append(row)
        return {'p': p, 'rows': rows, 'ctx': {'raw': None, 'pt': 0, 'ct': 0, 'trunc': False, 'used': 0, 'noinst': False, 'served': 'llm-detector', 'calls': 0}, 'calls': 0, 'errors': 0}

    _fc_todo = [p for p in _fc_projects if (p['pid'], p['sha']) not in _fc_cached]
    _fc_hits = len(_fc_projects) - len(_fc_todo)

    FC_PART_MAX_CHARS = 100000     # rule text longer than this is asked in parts (one request failed for size at about 165,000 characters)

    def _fc_parts(text, n):
        """Split text into pieces of at most n characters, on line boundaries where possible."""
        if len(text) <= n:
            return [text]
        out, cur, size = [], [], 0
        for ln in text.split('\n'):
            while len(ln) > n:
                if cur:
                    out.append('\n'.join(cur)); cur, size = [], 0
                out.append(ln[:n]); ln = ln[n:]
            if size + len(ln) + 1 > n and cur:
                out.append('\n'.join(cur)); cur, size = [], 0
            cur.append(ln); size += len(ln) + 1
        if cur:
            out.append('\n'.join(cur))
        return out

    def _fc_valid(a, allowed, key='choice'):
        if a.get('type') == 'refusal':
            return 'refusal'
        return a.get(key) if a.get('type') == 'choice' and a.get(key) in allowed else 'unparsed'

    def _fc_row(it, purpose, pconf, pprobs, rule, rconf, rprobs, noinst, psource, pbasis, served, pt, ct, raw):
        if psource == 'template':
            rule_state, basis, eff = 'disallowed_default', 'app_filled_field', 'disallowed'      # not asked: text arriving in an app-filled field is context, the purpose sets it aside
        else:
            rule_state = 'allowed' if rule == 'allowed' else ('disallowed_explicit' if rule == 'disallowed' else 'disallowed_default')
            basis = 'stated' if rule in ('allowed', 'disallowed') else 'default'
            eff = 'allowed' if rule == 'allowed' else 'disallowed'
        return {'iid': it['iid'], 'field': it['f'], 'q': it['q'], 'purpose': purpose, 'pconf': pconf, 'pprobs': pprobs, 'rule': rule, 'rconf': rconf, 'rprobs': rprobs,
                'basis': basis, 'eff': eff, 'noinst': noinst, 'pbasis': pbasis, 'served': served, 'pt': pt, 'ct': ct, 'raw': raw, 'rule_state': rule_state, 'psource': psource,
                'reasons': it['reasons'], 'deliv': it['deliv'], 'conflict': bool(purpose == 'ai_output' and it['deliv'] and psource != 'template')}

    def _fc_one(p):
        calls = errors = 0
        pt = ct = 0
        rows = []
        tpl_items = [it for it in p['items'] if it['app']]
        ask_items = [it for it in p['items'] if not it['app']]
        for it in tpl_items:
            rows.append(_fc_row(it, 'ai_output', 1.0, None, 'not_asked', None, None, False, 'template', 'template', None, 0, 0, None))
        served, truncated, used_i = None, False, len(p['instr'])
        sec = p['sec']
        has_text = bool(p['instr'].strip() or p['ft'].strip() or sec.strip())
        if ask_items and has_text:
            instr = p['instr']
            def state(instr_, sec_):
                s = 'Project: %s\n\nInstructions:\n%s' % (p['name'], instr_ or '(none)')
                if p['ft']:
                    s += '\n\nTemplate fields text:\n%s' % p['ft']
                if sec_:
                    s += '\n\nTemplate item texts (every item, in order):\n%s' % sec_
                return s
            qs = {}
            for i, it in enumerate(ask_items):
                ask = 'Field "%s"' % it['f'] + (' (the field asks: %s)' % it['q'] if it['q'] else '')
                qs['p%d' % i] = {'type': 'choice', 'criteria': FC_PURPOSE_CRITERIA, 'instructions': ask + '. Given this text, what is this field for?'}
                qs['r%d' % i] = {'type': 'choice', 'criteria': FC_RULE_CRITERIA, 'instructions': ask + ". Do the project instructions or any item text (the state) allow using an AI assistant or LLM to produce this field's content?"}
            # The whole rule text is read. If it is too long for one request it is split on line boundaries into parts and each part is asked the same questions;
            # per field the answers are merged: the rule is 'allowed' if any part allows it, else 'disallowed' if any part forbids it, else 'not_stated';
            # the purpose is the most confident answer. Nothing is cut (a part that still fails for size is split in two and asked again).
            doc = state(instr, sec)
            def ask(text, depth=0):
                body = {'model': MODEL, 'state': text, 'questions': qs}
                j, err, code = wi_post(body, timeout=300)
                n = 1
                if j is None and depth < 3 and code in (400, 413, 422) and any(w in (err or '').lower() for w in ('token', 'length', 'long', 'context', 'size')):
                    halves = _fc_parts(text, max(len(text) // 2 + 1000, 2000))
                    if len(halves) > 1:
                        out = []
                        for h in halves:
                            js, e2, n2 = ask(h, depth + 1)
                            n += n2
                            if js is None:
                                return None, e2, n
                            out += js
                        return out, None, n
                return ([j] if j is not None else None), err, n
            parts = _fc_parts(doc, FC_PART_MAX_CHARS)
            if len(parts) > 1:
                parts = ['Project: %s\n(Part %d of %d of this project\'s text. Other parts are asked separately: answer from this part only.)\n\n%s' % (p['name'], k + 1, len(parts), t) for k, t in enumerate(parts)]
            js = []
            for t in parts:
                got, err, n = ask(t)
                calls += n
                if got is None:
                    return {'p': p, 'error': err, 'calls': calls}
                js += got
            for j in js:
                u = j.get('usage') or {}
                pt += int(u.get('input_tokens') or 0)
                ct += int(u.get('output_tokens') or 0)
            served = js[0].get('model')
            for i, it in enumerate(ask_items):
                pas = [(j.get('answers') or {}).get('p%d' % i) or {} for j in js]
                ras = [(j.get('answers') or {}).get('r%d' % i) or {} for j in js]
                pa = max(pas, key=lambda x: (_fc_valid(x, FC_PURPOSES) in FC_PURPOSES, x.get('confidence') or 0))
                rv = [(_fc_valid(x, FC_RULE_CRITERIA), x) for x in ras]
                pick = next((w for w in ('allowed', 'disallowed', 'not_stated') if any(v == w for v, _ in rv)), None)
                ra = max([x for v, x in rv if v == pick], key=lambda x: x.get('confidence') or 0) if pick else ras[0]
                row = _fc_row(it, _fc_valid(pa, FC_PURPOSES), pa.get('confidence'), pa.get('probabilities'), _fc_valid(ra, FC_RULE_CRITERIA), ra.get('confidence'), ra.get('probabilities'),
                              False, 'jev', 'instructions and item texts', served, 0, 0, None)
                if any(v == 'allowed' for v, _ in rv) and any(v == 'disallowed' for v, _ in rv):
                    row['basis'] = 'stated (parts disagree: one part allows, another forbids)'
                rows.append(row)
            j = js if len(js) > 1 else js[0]
            return {'p': p, 'rows': rows, 'ctx': {'raw': json.dumps(j), 'pt': pt, 'ct': ct, 'trunc': truncated, 'used': used_i, 'noinst': False, 'served': served, 'calls': calls}, 'calls': calls, 'errors': 0}
        # no text at all (or every field is template-decided): label-only purpose per field, default rule
        for it in ask_items:
            st = 'Project: %s\nField label: %s\nField question text: %s' % (p['name'], it['f'], it['q'] or '(none)')
            body = {'model': MODEL, 'state': st, 'questions': {'purpose': {'type': 'choice', 'instructions': 'What is this field for?', 'criteria': FC_PURPOSE_CRITERIA}}}
            j, err, code = wi_post(body)
            calls += 1
            if j is None:
                errors += 1
                continue
            u = j.get('usage') or {}
            pa = (j.get('answers') or {}).get('purpose') or {}
            served = j.get('model')
            rows.append(_fc_row(it, _fc_valid(pa, FC_PURPOSES), pa.get('confidence'), pa.get('probabilities'), 'not_stated', None, None, True, 'jev_label_only', 'label_only', served,
                                int(u.get('input_tokens') or 0), int(u.get('output_tokens') or 0), json.dumps(j)))
            pt += rows[-1]['pt']
            ct += rows[-1]['ct']
        if errors:
            return {'p': p, 'error': '%d of %d field purpose calls failed' % (errors, len(ask_items)), 'calls': calls}
        return {'p': p, 'rows': rows, 'ctx': {'raw': None, 'pt': pt, 'ct': ct, 'trunc': False, 'used': 0, 'noinst': bool(ask_items), 'served': served, 'calls': calls}, 'calls': calls, 'errors': 0}

    if FIELD_RULE_SOURCE == 'detector':      # no model call: works with RUN_INFERENCE off
        _fc_results = [_fc_detector_one(_fc_p) for _fc_p in _fc_todo]
    elif RUN_INFERENCE and wi_cap_ok():
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as _fc_ex:
            _fc_results = list(_fc_ex.map(_fc_one, _fc_todo))
    else:
        _fc_results = []
        wi_skip('field_context', len(_fc_todo), '(project, rule text version) requests not asked: fields keep no purpose or rule yet (views show them unresolved)')

    _FC_ITEM_COLS = ('PROJECT_ID, DEST_ITEM_ID, MODEL, PROMPT_VERSION, FIELD_LABEL, PROJECT_NAME, QUESTION_TEXT, PURPOSE, CONFIDENCE, PROBABILITIES, SERVED_MODEL, PROMPT_TOKENS, COMPLETION_TOKENS, RAW_OUTPUT, '
                     'RUN_ID, LABELLED_AT, RULE, RULE_CONFIDENCE, RULE_PROBABILITIES, RULE_BASIS, EFFECTIVE_RULE, CONTEXT_SHA256, NO_INSTRUCTIONS, PURPOSE_BASIS, '
                     'RULE_STATE, RULE_TEXT_SHA256, PURPOSE_SOURCE, TEMPLATE_REASONS, TEMPLATE_DELIVERABLE, PURPOSE_CONFLICT')
    _fc_calls = _fc_err = _fc_pt = _fc_ct = _fc_unparsed = 0
    for _r in _fc_results:
        _fc_calls += _r.get('calls', 0)
        if 'error' in _r:
            _fc_err += 1
            continue
        p, ctx = _r['p'], _r['ctx']
        _fc_pt += ctx['pt']
        _fc_ct += ctx['ct']
        _fc_unparsed += sum(1 for x in _r['rows'] if x['purpose'] == 'unparsed' or x['rule'] == 'unparsed')
        for _t in ('FIELD_PURPOSE', 'FIELD_CONTEXT'):
            wi_dc.query("DELETE FROM %s.%s WHERE PROJECT_ID = %s AND MODEL = %s AND PROMPT_VERSION = %s AND RULE_TEXT_SHA256 = %s" % (WI_SCHEMA, _t, wi_sqlstr(p['pid']), wi_sqlstr(MODEL), wi_sqlstr(FIELD_RULE_VERSION), wi_sqlstr(p['rule_sha'])))
        wi_insert_json('FIELD_PURPOSE', _FC_ITEM_COLS,
            "%s, f.value:iid::string, %s, %s, f.value:field::string, %s, f.value:q::string, f.value:purpose::string, f.value:pconf::float, f.value:pprobs, f.value:served::string, f.value:pt::number, f.value:ct::number, f.value:raw::string, "
            "%s, CURRENT_TIMESTAMP(), f.value:rule::string, f.value:rconf::float, f.value:rprobs, f.value:basis::string, f.value:eff::string, %s, f.value:noinst::boolean, f.value:pbasis::string, "
            "f.value:rule_state::string, %s, f.value:psource::string, f.value:reasons::string, f.value:deliv::boolean, f.value:conflict::boolean"
            % (wi_sqlstr(p['pid']), wi_sqlstr(MODEL), wi_sqlstr(FIELD_RULE_VERSION), wi_sqlstr(p['name']), wi_sqlstr(RUN_ID), wi_sqlstr(p['sha']), wi_sqlstr(p['rule_sha'])), _r['rows'], chunk=20,      # two runs can both delete and then both insert: the second insert finds the rows and adds nothing
            unless="t.PROJECT_ID = %s AND t.DEST_ITEM_ID = f.value:iid::string AND t.MODEL = %s AND t.PROMPT_VERSION = %s AND t.RULE_TEXT_SHA256 = %s" % (wi_sqlstr(p['pid']), wi_sqlstr(MODEL), wi_sqlstr(FIELD_RULE_VERSION), wi_sqlstr(p['rule_sha'])))
        wi_insert_json('FIELD_CONTEXT',
            'PROJECT_ID, CONTEXT_SHA256, MODEL, PROMPT_VERSION, PROJECT_NAME, INSTRUCTIONS_CHARS, INSTRUCTIONS_USED_CHARS, TRUNCATED, FIELDS_TEXT_CHARS, NO_INSTRUCTIONS, FIELDS_ASKED, RAW_OUTPUT, PROMPT_TOKENS, COMPLETION_TOKENS, RUN_ID, LABELLED_AT, SERVED_MODEL, '
            'RULE_TEXT_SHA256, ITEM_TEXTS_COUNT, ITEM_TEXTS_CHARS, ITEM_TEXTS_USED_CHARS, ITEM_TEXTS_TRUNCATED',
            "%s, %s, %s, %s, %s, f.value:ichars::number, f.value:used::number, f.value:trunc::boolean, f.value:ftchars::number, f.value:noinst::boolean, f.value:fields::string, f.value:raw::string, f.value:pt::number, f.value:ct::number, %s, CURRENT_TIMESTAMP(), f.value:served::string, "
            "%s, f.value:n_it::number, f.value:it_total::number, f.value:it_used::number, f.value:it_trunc::boolean"
            % (wi_sqlstr(p['pid']), wi_sqlstr(p['sha']), wi_sqlstr(MODEL), wi_sqlstr(FIELD_RULE_VERSION), wi_sqlstr(p['name']), wi_sqlstr(RUN_ID), wi_sqlstr(p['rule_sha'])),
            [{'ichars': len(p['instr']), 'used': ctx['used'], 'trunc': ctx['trunc'], 'ftchars': len(p['ft']), 'noinst': ctx['noinst'], 'fields': '\n'.join(it['f'] for it in p['items']),
              'raw': ctx['raw'], 'pt': ctx['pt'], 'ct': ctx['ct'], 'served': ctx['served'], 'n_it': p['n_it'], 'it_total': p['it_total'], 'it_used': p['it_used'], 'it_trunc': p['it_trunc']}],
            unless="t.PROJECT_ID = %s AND t.MODEL = %s AND t.PROMPT_VERSION = %s AND t.RULE_TEXT_SHA256 = %s" % (wi_sqlstr(p['pid']), wi_sqlstr(MODEL), wi_sqlstr(FIELD_RULE_VERSION), wi_sqlstr(p['rule_sha'])))

    wi_write_ledger('field_context', len(_fc_projects), _fc_calls, _fc_hits, _fc_err, _fc_pt, _fc_ct,
                    'one proxy call per (project, rule text version) with any text (instructions, fields text or item texts), two questions per non-app-filled field; app-filled fields are decided from the template and cost nothing; '
                    'projects with no text at all make one purpose call per field and take the default rule; errors are not cached', version=FIELD_RULE_VERSION)
    wi_context_run = pd.DataFrame([{'project_versions': len(_fc_projects), 'as_of_versions': sum(1 for p in _fc_projects if p['asof']), 'cache_hits': _fc_hits, 'proxy_calls': _fc_calls, 'errors': _fc_err,
                                    'unparsed_answers': _fc_unparsed, 'input_tokens': _fc_pt, 'output_tokens': _fc_ct, 'first_error': next((r['error'] for r in _fc_results if 'error' in r), None)}])
    print(wi_context_run.to_dict('records')[0])
    wi_mark('Field context with Jev: purpose and AI rule per field (and ledger row)')
    wi_done_context = RUN_ID
