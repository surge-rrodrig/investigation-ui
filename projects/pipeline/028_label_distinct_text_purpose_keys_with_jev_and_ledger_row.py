# Cell 28: Label distinct (text, purpose) keys with Jev (and ledger row)
# type CODE, cellId b2825172-f23e-4be5-a5cc-4cfb1a16211d

if WI_IDLE:
    print('idle run (no pending request): cell skipped')
else:
    _wi_dep_wi_done_labels = wi_done_context  # runs after the previous step (Hex may otherwise reorder independent cells)
    # Nomination: labels via Jev, relative to the purpose of the field, for (a) every logged paste and (b) the delivered ROOT text of every deliverable field (parity item 15).
    # One proxy call per distinct (text, purpose) not yet cached for (sha, purpose, MODEL, PROMPT_VERSION). The label prompt is unchanged from stage 6 (PROMPT_VERSION jev-v3), so cached labels stay valid;
    # a root text identical to a paste shares its cached label. Root texts longer than ROOT_LABEL_MAX_CHARS are cut before sending (the sha and TEXT_LENGTH are those of the full text).
    # Pastes at the 5,000-character cap are labelled on their stored prefix (flagged TEXT_CAPPED in the views). The field's purpose comes from the rule-text version in force at submission (RESPONSE_RULE_TEXT).
    if FORCE_RERUN:   # force rerun: clear this model + prompt version's cached labels
        wi_dc.query("DELETE FROM %s.PASTE_LABELS WHERE MODEL = %s AND PROMPT_VERSION = %s" % (WI_SCHEMA, wi_sqlstr(MODEL), wi_sqlstr(PROMPT_VERSION)))
    PL_LABELS = ['request_to_write_answer', 'assistant_reply_framing', 'chat_interface_text', 'unfilled_placeholder', 'none']
    PL_CRITERIA = {
        'request_to_write_answer': 'The text asks an AI assistant to produce, rewrite, shorten, translate or improve the content this field is supposed to contain (for example "rewrite this to sound more natural", "make it 150 words", "write a challenging prompt about X for this task"), rather than being that content. In a prompt-writing field, a prompt addressed to a model to carry out a task IS the content and is not this.',
        'assistant_reply_framing': 'Wording an AI assistant addresses to the person who asked it, left in the text, such as "Here is a revised version...", "Certainly!" or "Let me know if you would like...".',
        'chat_interface_text': 'Chat app interface text or transcript markers, such as "You said", "Gemini said", "Thought for 12s" or an AI disclaimer.',
        'unfilled_placeholder': 'A template placeholder left unfilled, such as "[insert ...]" or "<your answer here>".',
        'none': 'The content this field is meant to hold, with none of the above.',
    }
    PL_PURPOSE_PHRASE = {
        'ai_prompt': 'This text was pasted into a field where the worker writes a prompt for an AI model or agent.',
        'worker_writing': "This text was pasted into a field where the worker gives their own written answer, explanation, rationale or evaluation.",
        'reference_material': 'This text was pasted into a field where the worker records links, file names, ids, uploads or personal details.',
        'other': 'This text was pasted into a task field of another kind.',
        'unknown': 'This text was pasted somewhere that is not a task field (a terminal, code editor or instructions page).',
    }

    # Scope: every analysed worker, not only this run's (the cache is keyed by text and purpose, and the views read one label set for everyone), so a worker built with inference off is labelled by the next run with it on.
    _pl_w = wi_dc.query("SELECT DISTINCT EUID AS E FROM %s.RESP_SCOPE" % WI_SCHEMA)
    _pl_eus = ', '.join(wi_sqlstr(x) for x in sorted(set(_pl_w['E']))) or "''"
    # Distinct (text, purpose) keys. Item destinations take their field's cached purpose (context prompt version, rule text version of the response); non-item surfaces are 'unknown'.
    _pl_fp = ("LEFT JOIN %s.RESPONSE_RULE_TEXT rrt ON rrt.TASK_RESPONSE_ID = %%s LEFT JOIN %s.FIELD_PURPOSE fp ON fp.PROJECT_ID = %%s AND fp.DEST_ITEM_ID = %%s AND fp.MODEL = %s AND fp.PROMPT_VERSION = %s AND fp.RULE_TEXT_SHA256 = rrt.RULE_TEXT_SHA256"
              % (WI_SCHEMA, WI_SCHEMA, wi_sqlstr(MODEL), wi_sqlstr(FIELD_RULE_VERSION)))
    _pl_keys = wi_dc.query(
        "SELECT k.S AS S, k.P AS P, ANY_VALUE(k.X) AS X, ANY_VALUE(k.L) AS L FROM ("
        "SELECT e.TEXT_SHA256 AS S, CASE WHEN e.DEST_ITEM_ID IS NULL THEN 'unknown' ELSE fp.PURPOSE END AS P, e.EVENT_TEXT AS X, e.TEXT_LENGTH AS L "
        "FROM %s.EVENTS e " % WI_SCHEMA + (_pl_fp % ('e.TASK_RESPONSE_ID', 'e.PROJECT_ID', 'e.DEST_ITEM_ID')) +
        " WHERE e.EUID IN (%s) AND e.ACTION = 'pasted' AND e.TEXT_LENGTH > 0 " % _pl_eus +
        "UNION ALL SELECT SHA2(rf.ROOT_TEXT, 256), fp.PURPOSE, LEFT(rf.ROOT_TEXT, %d), LENGTH(rf.ROOT_TEXT) FROM %s.ROOT_FIELD_TEXT rf " % (int(ROOT_LABEL_MAX_CHARS), WI_SCHEMA) +
        "JOIN %s.TEMPLATE_FIELDS tf ON tf.PROJECT_ID = rf.PROJECT_ID AND tf.ITEM_ID = rf.ITEM_ID AND tf.IS_DELIVERABLE " % WI_SCHEMA + (_pl_fp % ('rf.TASK_RESPONSE_ID', 'rf.PROJECT_ID', 'rf.ITEM_ID')) +
        " WHERE rf.EUID IN (%s) AND rf.ROOT_LEN >= 20) k GROUP BY 1, 2" % _pl_eus)
    _pl_cached = wi_dc.query("SELECT TEXT_SHA256 AS S, FIELD_PURPOSE AS P FROM %s.PASTE_LABELS WHERE MODEL = %s AND PROMPT_VERSION = %s AND FIELD_PURPOSE IS NOT NULL"
                             % (WI_SCHEMA, wi_sqlstr(MODEL), wi_sqlstr(PROMPT_VERSION)))
    _pl_cached = set(zip(_pl_cached['S'], _pl_cached['P']))
    _pl_nopurpose = int(_pl_keys['P'].isna().sum())             # item destinations whose purpose call failed: not labelled, not cached
    _pl_keys = _pl_keys[_pl_keys['P'].notna()]
    _pl_total = len(_pl_keys)
    _pl_todo = [r for _, r in _pl_keys.iterrows() if (r['S'], r['P']) not in _pl_cached]
    _pl_hits = _pl_total - len(_pl_todo)
    _pl_short = [r for r in _pl_todo if int(r['L']) < 20]
    _pl_aiout = [r for r in _pl_todo if int(r['L']) >= 20 and r['P'] == 'ai_output']
    _pl_calls = [r for r in _pl_todo if int(r['L']) >= 20 and r['P'] != 'ai_output']

    def _pl_one(r):
        body = {'model': MODEL, 'state': r['X'],
                'questions': {'label': {'type': 'choice', 'instructions': PL_PURPOSE_PHRASE.get(r['P'], PL_PURPOSE_PHRASE['other']) + ' Which criterion best describes the text?', 'criteria': PL_CRITERIA}}}
        j, err, code = wi_post(body)
        if j is None:
            return {'error': err}
        a = (j.get('answers') or {}).get('label') or {}
        typ = a.get('type')
        if typ == 'refusal':
            label = 'refusal'
        elif typ == 'choice' and a.get('choice') in PL_LABELS:
            label = a['choice']
        else:
            return {'error': 'unexpected answer shape: ' + wi_mask(json.dumps(a)[:200])}
        u = j.get('usage') or {}
        return {'sha': r['S'], 'purpose': r['P'], 'label': label, 'raw': json.dumps(j), 'pt': int(u.get('input_tokens') or 0), 'ct': int(u.get('output_tokens') or 0),
                'len': int(r['L']), 'conf': a.get('confidence'), 'probs': a.get('probabilities'), 'served': j.get('model')}

    if RUN_INFERENCE and wi_cap_ok():
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as _pl_ex:
            _pl_results = list(_pl_ex.map(_pl_one, _pl_calls))
    else:
        _pl_results = []
        wi_skip('paste_labels', len(_pl_calls) + _pl_nopurpose, 'distinct (text, purpose) keys not labelled (%d) plus texts in fields with no purpose yet (%d, the field-context step was skipped or failed): they stay unlabelled (views show them as not labelled)' % (len(_pl_calls), _pl_nopurpose))

    _pl_ok = [x for x in _pl_results if 'error' not in x]
    _pl_bad = [x for x in _pl_results if 'error' in x]
    def _pl_plain(r, label):
        return {'sha': r['S'], 'purpose': r['P'], 'label': label, 'raw': None, 'pt': 0, 'ct': 0, 'len': int(r['L']), 'conf': None, 'probs': None, 'served': None}
    _pl_rows = list(_pl_ok) + [_pl_plain(r, 'skipped_short') for r in _pl_short] + [_pl_plain(r, 'expected_ai_output') for r in _pl_aiout]
    _pl_cols = 'TEXT_SHA256, FIELD_PURPOSE, MODEL, PROMPT_VERSION, LABEL, RAW_OUTPUT, PROMPT_TOKENS, COMPLETION_TOKENS, TEXT_LENGTH, RUN_ID, LABELLED_AT, CONFIDENCE, PROBABILITIES, SERVED_MODEL'
    _pl_exprs = ("f.value:sha::string, f.value:purpose::string, %s, %s, f.value:label::string, f.value:raw::string, f.value:pt::number, f.value:ct::number, f.value:len::number, %s, CURRENT_TIMESTAMP(), "
                 "f.value:conf::float, f.value:probs, f.value:served::string" % (wi_sqlstr(MODEL), wi_sqlstr(PROMPT_VERSION), wi_sqlstr(RUN_ID)))
    wi_insert_json('PASTE_LABELS', _pl_cols, _pl_exprs, _pl_rows,      # a key another run labelled meanwhile is not stored again
                   unless="t.TEXT_SHA256 = f.value:sha::string AND t.FIELD_PURPOSE = f.value:purpose::string AND t.MODEL = %s AND t.PROMPT_VERSION = %s" % (wi_sqlstr(MODEL), wi_sqlstr(PROMPT_VERSION)))

    _pl_written = int(wi_dc.query("SELECT COUNT(*) AS N FROM %s.PASTE_LABELS WHERE RUN_ID = %s AND MODEL = %s AND PROMPT_VERSION = %s"
                                  % (WI_SCHEMA, wi_sqlstr(RUN_ID), wi_sqlstr(MODEL), wi_sqlstr(PROMPT_VERSION))).iloc[0, 0])
    _pl_pt = sum(x['pt'] for x in _pl_ok)
    _pl_ct = sum(x['ct'] for x in _pl_ok)
    wi_write_ledger('paste_labels', _pl_total, len(_pl_calls), _pl_hits, len(_pl_bad) + _pl_nopurpose, _pl_pt, _pl_ct,
                    'considered = distinct (text, field purpose) keys; rows_sent = proxy calls (skipped_short under 20 chars and expected_ai_output make none); errors are not cached and include pastes whose field purpose is missing')
    wi_label_run = pd.DataFrame([{'distinct_keys': _pl_total, 'cache_hits': _pl_hits, 'to_label': len(_pl_todo), 'proxy_calls': len(_pl_calls), 'skipped_short': len(_pl_short),
                                  'expected_ai_output': len(_pl_aiout), 'errors': len(_pl_bad), 'no_purpose_rows': _pl_nopurpose, 'rows_written': _pl_written, 'rows_expected': len(_pl_rows),
                                  'input_tokens': _pl_pt, 'output_tokens': _pl_ct, 'first_error': (_pl_bad[0]['error'] if _pl_bad else None)}])
    print(wi_label_run.to_dict('records')[0])
    wi_mark('Label distinct (text, purpose) keys with Jev (and ledger row)')
    wi_done_labels = RUN_ID
