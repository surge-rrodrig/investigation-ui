# Cell 32: PASTE_RETENTION
# type CODE, cellId e5f9f5bc-2eb6-4d90-8058-82fab61ec83d

if WI_IDLE:
    print('idle run (no pending request): cell skipped')
else:
    _wi_dep_wi_done_retention = wi_done_views_a  # runs after the previous step (Hex may otherwise reorder independent cells)
    # PASTE_RETENTION: how much of each logged paste survives in the worker's delivered ROOT text (the worker's own version, before any reviewer edit).
    # Ported from the public Hex cell "Potentially Suspicious Events Diff vs Final Rationale": order-aware word-run retention (share of the paste's words surviving in consecutive runs
    # of >= 3 words, greedy match over a positional index) plus a chunk gate (>= 1 of ~12 evenly spaced 24-character slices of the paste appears verbatim in the field).
    # A field "holds" a paste when the paste is contained verbatim, or the chunk gate passes and retention >= 40. Stored paste text is capped at 5,000 characters (EVENTS.TEXT_CAPPED, true length in TRUE_TEXT_LENGTH):
    # a capped paste is measured on its stored prefix only (PREFIX_ONLY), and a capped length is never read as a shortfall.
    import html as rt_html
    RT_TAG, RT_WS = re.compile(r'<[^>]+>'), re.compile(r'\s+')
    RT_PASTE_CAP, RT_FINAL_CAP, RT_MIN_RUN, RT_MAX_STARTS, RT_CHUNK_N, RT_CHUNK_LEN, RT_HOLD_MIN_PCT = 4000, 20000, 3, 8, 12, 24, float(WIS_PASTE_HOLD_MIN_PCT)

    def rt_norm(s):
        if not isinstance(s, str) or not s:
            return ''
        return RT_WS.sub(' ', rt_html.unescape(RT_TAG.sub(' ', s))).strip()

    def rt_positions(s):
        m = {}
        for i, w in enumerate(s[:RT_FINAL_CAP].split()):
            ps = m.get(w)
            if ps is None:
                m[w] = {i}
            elif len(ps) < 200:
                ps.add(i)
        return m

    def rt_chunks(p):
        lp = len(p)
        if lp <= RT_CHUNK_LEN:
            return (p,)
        step = max(1, (lp - RT_CHUNK_LEN) // max(1, RT_CHUNK_N - 1))
        return tuple({p[i:i + RT_CHUNK_LEN] for i in range(0, lp - RT_CHUNK_LEN + 1, step)})

    def rt_retained(paste, final, fpos):
        """Returns (retained_pct, kept_words). Containment short-circuits to 100."""
        if not paste:
            return None, 0
        if not final:
            return 0.0, 0
        if paste in final:
            return 100.0, len(paste.split())
        pw = paste[:RT_PASTE_CAP].split()
        n = len(pw)
        if n == 0:
            return 0.0, 0
        kept, i = 0, 0
        while i < n:
            starts = fpos.get(pw[i])
            if not starts:
                i += 1
                continue
            best, tried = 1, 0
            for s in starts:
                if tried >= RT_MAX_STARTS:
                    break
                tried += 1
                L = 1
                while i + L < n:
                    nxt = fpos.get(pw[i + L])
                    if nxt is None or (s + L) not in nxt:
                        break
                    L += 1
                if L > best:
                    best = L
            if best >= RT_MIN_RUN:
                kept += best
                i += best
            else:
                i += 1
        return round(100.0 * kept / n, 1), kept

    def rt_measure(paste, final):
        """-> dict(verbatim, gate, pct, conforms, covered_pct) of paste against one field text (both normalised)."""
        if not final:
            return {'verbatim': False, 'gate': False, 'pct': 0.0, 'conforms': False, 'covered': 0.0}
        verbatim = bool(paste) and paste in final
        gate = verbatim or any(c in final[:RT_FINAL_CAP] for c in rt_chunks(paste[:RT_PASTE_CAP]))
        fpos = rt_positions(final)
        pct, kept = rt_retained(paste, final, fpos)
        nfw = len(final.split())
        return {'verbatim': verbatim, 'gate': gate, 'pct': pct, 'conforms': bool(verbatim or (gate and pct is not None and pct >= RT_HOLD_MIN_PCT)),
                'covered': round(100.0 * min(kept, nfw) / nfw, 1) if nfw else 0.0}

    wi_dc.query("CREATE TABLE IF NOT EXISTS %s.PASTE_RETENTION (EUID STRING, TASK_RESPONSE_ID STRING, EVENT_INDEX NUMBER, EVENT_TIME TIMESTAMP_NTZ, TEXT_SHA256 STRING, TEXT_LENGTH NUMBER, PASTE_CAPPED BOOLEAN, DEST_ITEM_ID STRING, DEST_FIELD_LABEL STRING, ROOT_FIELD_FOUND BOOLEAN, ROOT_VERBATIM BOOLEAN, ROOT_CHUNK_GATE BOOLEAN, ROOT_RETAINED_PCT FLOAT, ROOT_CONFORMS BOOLEAN, ROOT_FIELD_COVERED_PCT FLOAT, CURRENT_RETAINED_PCT FLOAT, CURRENT_CONFORMS BOOLEAN, BEST_HOME_FIELD STRING, BEST_HOME_PCT FLOAT, RUN_ID STRING)" % WI_SCHEMA)
    for _c, _ty in (('PREFIX_ONLY', 'BOOLEAN'), ('TRUE_TEXT_LENGTH', 'NUMBER')):
        if _c not in [c.upper() for c in wi_table_columns('PASTE_RETENTION')]:
            wi_dc.query("ALTER TABLE %s.PASTE_RETENTION ADD COLUMN %s %s" % (WI_SCHEMA, _c, _ty))
    _rt_p = wi_dc.query("SELECT EUID AS EU, TASK_RESPONSE_ID AS TR, EVENT_INDEX AS EI, EVENT_TIME AS ET, TEXT_SHA256 AS SHA, TEXT_LENGTH AS L, TEXT_CAPPED AS CAP, TRUE_TEXT_LENGTH AS TL, DEST_ITEM_ID AS IID, DEST_ITEM_LABEL AS LBL, EVENT_TEXT AS X "
                        "FROM %s.PASTE_EVENTS_LABELLED WHERE EUID IN (%s) AND (TEXT_LENGTH >= 200 OR (PASTE_LABEL IS NOT NULL AND PASTE_LABEL NOT IN ('none', 'skipped_short')))" % (WI_SCHEMA, WI_EU_LIST))
    _rt_f = wi_dc.query("SELECT TASK_RESPONSE_ID AS TR, ITEM_ID AS IID, ITEM_LABEL AS LBL, ROOT_TEXT AS RT, CURRENT_TEXT AS CT FROM %s.ROOT_FIELD_TEXT WHERE EUID IN (%s)" % (WI_SCHEMA, WI_EU_LIST))
    _rt_fields = {}
    for _, r in _rt_f.iterrows():
        _rt_fields.setdefault(r['TR'], []).append({'iid': r['IID'], 'lbl': r['LBL'], 'rt': rt_norm(r['RT']), 'ct': rt_norm(r['CT'])})
    _rt_rows = []
    for _, r in _rt_p.iterrows():
        paste = rt_norm(r['X'])
        fields = _rt_fields.get(r['TR'], [])
        logged = next((f for f in fields if r['IID'] and f['iid'] == r['IID']), None) or next((f for f in fields if r['LBL'] and f['lbl'] and f['lbl'].strip().lower() == str(r['LBL']).strip().lower()), None)
        mr = rt_measure(paste, logged['rt']) if logged else None
        mc = rt_measure(paste, logged['ct']) if logged else None
        homes = [(rt_measure(paste, f['rt']), f['lbl']) for f in fields if f['rt']]
        homes = [(m, l) for m, l in homes if m['conforms']]
        best = max(homes, key=lambda t: (t[0]['pct'] or 0)) if homes else None
        _rt_rows.append({'eu': r['EU'], 'tr': r['TR'], 'ei': int(r['EI']), 'et': str(r['ET']), 'sha': r['SHA'], 'len': int(r['L']), 'capped': bool(r['CAP']), 'tlen': int(r['TL']),
                         'iid': r['IID'], 'lbl': logged['lbl'] if logged else r['LBL'], 'found': bool(logged),
                         'verb': bool(mr and mr['verbatim']), 'gate': bool(mr and mr['gate']), 'pct': mr['pct'] if mr else None, 'conf': bool(mr and mr['conforms']),
                         'cov': mr['covered'] if mr else None, 'cpct': mc['pct'] if mc else None, 'cconf': bool(mc and mc['conforms']),
                         'bhome': best[1] if best else None, 'bpct': best[0]['pct'] if best else None})
    wi_dc.query("DELETE FROM %s.PASTE_RETENTION WHERE EUID IN (%s)" % (WI_SCHEMA, WI_EU_LIST))
    wi_insert_json('PASTE_RETENTION',
        'EUID, TASK_RESPONSE_ID, EVENT_INDEX, EVENT_TIME, TEXT_SHA256, TEXT_LENGTH, PASTE_CAPPED, DEST_ITEM_ID, DEST_FIELD_LABEL, ROOT_FIELD_FOUND, ROOT_VERBATIM, ROOT_CHUNK_GATE, ROOT_RETAINED_PCT, ROOT_CONFORMS, ROOT_FIELD_COVERED_PCT, CURRENT_RETAINED_PCT, CURRENT_CONFORMS, BEST_HOME_FIELD, BEST_HOME_PCT, RUN_ID, PREFIX_ONLY, TRUE_TEXT_LENGTH',
        "f.value:eu::string, f.value:tr::string, f.value:ei::number, f.value:et::timestamp_ntz, f.value:sha::string, f.value:len::number, f.value:capped::boolean, f.value:iid::string, f.value:lbl::string, f.value:found::boolean, f.value:verb::boolean, f.value:gate::boolean, f.value:pct::float, f.value:conf::boolean, f.value:cov::float, f.value:cpct::float, f.value:cconf::boolean, f.value:bhome::string, f.value:bpct::float, %s, f.value:capped::boolean, f.value:tlen::number" % wi_sqlstr(RUN_ID),
        _rt_rows, chunk=25)
    _rt_sum = wi_dc.query("SELECT COUNT(*) AS ROWS_, COUNT_IF(ROOT_FIELD_FOUND) AS WITH_ROOT_FIELD, COUNT_IF(ROOT_VERBATIM) AS VERBATIM_IN_ROOT, COUNT_IF(ROOT_CONFORMS) AS CONFORMS, COUNT_IF(PASTE_CAPPED) AS CAPPED FROM %s.PASTE_RETENTION WHERE EUID IN (%s)" % (WI_SCHEMA, WI_EU_LIST))
    print('PASTE_RETENTION:', _rt_sum.to_dict('records')[0])
    wi_mark('PASTE_RETENTION')
    wi_done_retention = RUN_ID
