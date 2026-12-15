# Cell 34: Leg (ii) conforms with Jev noul (and ledger row)
# type CODE, cellId 2c97e9a6-e0e9-469c-bbf8-d931da11b520

if WI_IDLE:
    print('idle run (no pending request): cell skipped')
else:
    _wi_dep_wi_done_conforms = wi_done_retention  # runs after the previous step (Hex may otherwise reorder independent cells)
    # LEG (ii) OF THE PRODUCTION-ARTIFACT TEST (parity item 15), the Jev "noul" call: does the delivered text conform to the artifact?
    # Method 3a2: an artifact is anchor-grade only with both legs: (i) it appears verbatim in a logged paste or in the delivered root text, and (ii) the delivered text conforms to it
    # OR it recurs across the worker's tasks. Recurrence is SQL (ARTIFACT_LEADS). The conforms question is asked only for pastes that already pass every other gate:
    # a non-none label at confidence >= 0.6, a destination field that is not app-filled / not AI output and whose rule is disallowed (explicit or default), a delivered root text for that field,
    # and no recurrence yet (a recurring artifact already has leg (ii)). Key: (sha of the artifact text, sha of the delivered text) + model + CONFORMS_PROMPT_VERSION: each distinct pair is asked once.
    # Root-text candidates have no conforms question (the artifact IS the delivered text): they can only meet leg (ii) by recurrence.
    CF_MIN_LABEL_CONF = WIS_PASTE_LABEL_MIN_CONFIDENCE
    if FORCE_RERUN:
        wi_dc.query("DELETE FROM %s.ARTIFACT_CONFORMS WHERE MODEL = %s AND PROMPT_VERSION = %s" % (WI_SCHEMA, wi_sqlstr(MODEL), wi_sqlstr(CONFORMS_PROMPT_VERSION)))
    # Scope: every analysed worker, not only this run's (the cache is keyed by the two texts, and the views read one answer set for everyone), like the labels cell.
    _cf_w = wi_dc.query("SELECT DISTINCT EUID AS E FROM %s.RESP_SCOPE" % WI_SCHEMA)
    _cf_eus = ', '.join(wi_sqlstr(x) for x in sorted(set(_cf_w['E']))) or "''"
    _cf_sql = """
WITH p AS (
  SELECT e.EUID, e.TASK_RESPONSE_ID, e.TASK_ID, e.DEST_ITEM_ID, e.TEXT_SHA256 AS ASHA, e.TEXT_LENGTH AS ALEN, e.TEXT_CAPPED AS ACAPPED, e.EVENT_TEXT AS ATXT, e.PASTE_LABEL,
    LOWER(REGEXP_REPLACE(LEFT(e.EVENT_TEXT, 200), '[^A-Za-z0-9]+', ' ')) AS SKEL
  FROM __S__.PASTE_EVENTS_LABELLED e
  LEFT JOIN __S__.TEMPLATE_FIELDS tf ON tf.PROJECT_ID = e.PROJECT_ID AND tf.ITEM_ID = e.DEST_ITEM_ID
  WHERE e.EUID IN (__EUIDS__) AND e.DEST_ITEM_ID IS NOT NULL AND e.PASTE_LABEL IS NOT NULL
    AND e.PASTE_LABEL NOT IN ('none', 'skipped_short', 'expected_ai_output', 'unparsed', 'refusal')
    AND COALESCE(e.LABEL_CONFIDENCE, 0) >= __MINCONF__ AND e.RULE_STATE IN ('disallowed_explicit', 'disallowed_default')
    AND COALESCE(e.FIELD_PURPOSE, '') <> 'ai_output' AND NOT COALESCE(tf.APP_FILLED, FALSE)
),
rs AS (SELECT EUID, ASHA, COUNT(DISTINCT TASK_ID) AS T_SHA FROM p GROUP BY 1, 2),
rk AS (SELECT EUID, SKEL, COUNT(DISTINCT TASK_ID) AS T_SKEL FROM p GROUP BY 1, 2),
rec AS (
  SELECT p.*, rs.T_SHA, rk.T_SKEL FROM p JOIN rs ON rs.EUID = p.EUID AND rs.ASHA = p.ASHA JOIN rk ON rk.EUID = p.EUID AND rk.SKEL = p.SKEL
)
SELECT rec.ASHA AS ASHA, SHA2(rd.ROOT_TEXT, 256) AS DSHA, ANY_VALUE(rec.ATXT) AS ATXT, ANY_VALUE(rec.ALEN) AS ALEN, ANY_VALUE(rec.ACAPPED) AS ACAPPED, ANY_VALUE(rd.ROOT_TEXT) AS DTXT, ANY_VALUE(LENGTH(rd.ROOT_TEXT)) AS DLEN
FROM rec JOIN __S__.ROOT_FIELD_TEXT rd ON rd.TASK_RESPONSE_ID = rec.TASK_RESPONSE_ID AND rd.ITEM_ID = rec.DEST_ITEM_ID AND COALESCE(rd.ROOT_TEXT, '') <> ''
WHERE rec.T_SHA < 2 AND rec.T_SKEL < 2
GROUP BY 1, 2
""".replace('__S__', WI_SCHEMA).replace('__EUIDS__', _cf_eus).replace('__MINCONF__', repr(CF_MIN_LABEL_CONF))
    _cf_keys = wi_dc.query(_cf_sql)
    _cf_cached = wi_dc.query("SELECT ARTIFACT_SHA256 AS A, DELIVERED_SHA256 AS D FROM %s.ARTIFACT_CONFORMS WHERE MODEL = %s AND PROMPT_VERSION = %s" % (WI_SCHEMA, wi_sqlstr(MODEL), wi_sqlstr(CONFORMS_PROMPT_VERSION)))
    _cf_cached = set(zip(_cf_cached['A'], _cf_cached['D']))
    _cf_todo = [r for _, r in _cf_keys.iterrows() if (r['ASHA'], r['DSHA']) not in _cf_cached]
    _cf_hits = len(_cf_keys) - len(_cf_todo)
    CF_QUESTION = ("A is text the worker pasted into the task. It is suspected to be something said to or by an AI assistant while a text was being produced: a request to write, answer or revise; "
                   "a remark announcing or framing an output (for example 'Here is a revised version', 'Here are 5 questions'); a list of constraints to follow; or a placeholder to fill in. "
                   "B is the worker's delivered text for the field. Was B produced in response to A: does B do what A asks or announces (it is the answer or revision A requests, it has the count or structure A states, "
                   "it obeys A's constraints, or it fills A's placeholder)? Answer false when A is simply a piece of B's own content (a sentence, passage or fragment of the delivered text itself), "
                   "or when A is a request or remark that B does not carry out.")
    CF_CRITERIA = {'true': 'B is the output that A asks for, announces or constrains: B carries out A.',
                   'false': "A is only a sentence, passage or fragment of B's own content, or B does not carry out A, or the two are unrelated."}

    def _cf_one(r):
        a, d = str(r['ATXT'])[:CONFORMS_ARTIFACT_MAX_CHARS], str(r['DTXT'])[:CONFORMS_DELIVERED_MAX_CHARS]
        body = {'model': MODEL, 'state': 'A (pasted text):\n%s\n\nB (delivered text):\n%s' % (a, d), 'questions': {'conforms': {'type': 'noul', 'instructions': CF_QUESTION, 'criteria': CF_CRITERIA}}}
        j, err, code = wi_post(body)
        if j is None:
            return {'error': err}
        ans = (j.get('answers') or {}).get('conforms') or {}
        if ans.get('type') != 'noul' or not isinstance(ans.get('noul'), (int, float)):
            return {'error': 'unexpected answer shape: ' + wi_mask(json.dumps(ans)[:200])}
        u = j.get('usage') or {}
        return {'a': r['ASHA'], 'd': r['DSHA'], 'noul': float(ans['noul']), 'raw': json.dumps(j), 'pt': int(u.get('input_tokens') or 0), 'ct': int(u.get('output_tokens') or 0),
                'alen': int(r['ALEN']), 'asent': len(a), 'dlen': int(r['DLEN']), 'dsent': len(d), 'served': j.get('model')}

    if RUN_INFERENCE and wi_cap_ok():
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as _cf_ex:
            _cf_results = list(_cf_ex.map(_cf_one, _cf_todo))
    else:
        _cf_results = []
        wi_skip('artifact_conforms', len(_cf_todo), '(artifact, delivered text) pairs not asked: leg (ii) stays unanswered for them (CONFORMS_NOUL is null)')
    _cf_ok = [x for x in _cf_results if 'error' not in x]
    _cf_bad = [x for x in _cf_results if 'error' in x]
    wi_insert_json('ARTIFACT_CONFORMS', 'ARTIFACT_SHA256, DELIVERED_SHA256, MODEL, PROMPT_VERSION, NOUL, RAW_OUTPUT, PROMPT_TOKENS, COMPLETION_TOKENS, ARTIFACT_CHARS, ARTIFACT_CHARS_SENT, DELIVERED_CHARS, DELIVERED_CHARS_SENT, SERVED_MODEL, RUN_ID, ASKED_AT',
        "f.value:a::string, f.value:d::string, %s, %s, f.value:noul::float, f.value:raw::string, f.value:pt::number, f.value:ct::number, f.value:alen::number, f.value:asent::number, f.value:dlen::number, f.value:dsent::number, f.value:served::string, %s, CURRENT_TIMESTAMP()"
        % (wi_sqlstr(MODEL), wi_sqlstr(CONFORMS_PROMPT_VERSION), wi_sqlstr(RUN_ID)), _cf_ok, chunk=10,      # a pair another run asked meanwhile is not stored again
        unless="t.ARTIFACT_SHA256 = f.value:a::string AND t.DELIVERED_SHA256 = f.value:d::string AND t.MODEL = %s AND t.PROMPT_VERSION = %s" % (wi_sqlstr(MODEL), wi_sqlstr(CONFORMS_PROMPT_VERSION)))
    _cf_pt, _cf_ct = sum(x['pt'] for x in _cf_ok), sum(x['ct'] for x in _cf_ok)
    wi_write_ledger('artifact_conforms', len(_cf_keys), len(_cf_todo), _cf_hits, len(_cf_bad), _cf_pt, _cf_ct,
                    'one noul call per distinct (artifact text, delivered text) pair among pastes that pass every other gate and do not already recur; errors are not cached', version=CONFORMS_PROMPT_VERSION)
    wi_conforms_run = pd.DataFrame([{'candidate_pairs': len(_cf_keys), 'cache_hits': _cf_hits, 'proxy_calls': len(_cf_todo), 'errors': len(_cf_bad), 'input_tokens': _cf_pt, 'output_tokens': _cf_ct,
                                     'first_error': (_cf_bad[0]['error'] if _cf_bad else None)}])
    print(wi_conforms_run.to_dict('records')[0])
    wi_mark('Leg (ii) conforms with Jev noul (and ledger row)')
    wi_done_conforms = RUN_ID
