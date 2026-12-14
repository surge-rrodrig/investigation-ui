# Cell 41: Datadog: session data and replay tests
# type CODE, cellId 8d1f0a52-6c3b-4f7e-9a21-5b0e7c4d1a03

# DATADOG SESSION DATA (2026-12-07). For each worker of this run, plus a few analysed workers that have no Datadog rows for their latest analysis (backfill),
# reads the worker's page views and paste actions from Datadog's RUM events search (last DD_DAYS days), and runs the investigation skill's replay tests
# (typing rhythm by character class, correction shape, mouse movement during typing, browser-agent operation, long fields typed fast with no pause, text that arrives
# with no keystroke and no recorded paste, text deleted and typed back, text entered sooner after model output appeared than the output could be skimmed,
# the worker's own text copied out of a field and a different version typed back) on up to
# DD_REPLAY_MAX_VIEWS recordings of task pages. No model call. Tables: DD_VIEWS (one row per task-page view), DD_PASTES (one row per paste action),
# DD_REPLAY (one row per recording read, with the test results), DD_WORKER (one row per worker: counts, pooled results, flags).
# The project secret DATADOG_TOKEN is never printed or stored; error text is masked. This cell never fails the run: every error ends up in DD_WORKER.NOTE or DD_RUN_LOG.
# It runs after the request queue is finished, so a slow Datadog never delays an analysis; the app shows Datadog data when it arrives.
DD_ENABLED = True
DD_DAYS = WIS_DD_DAYS         # Datadog keeps recordings about 30 days
DD_BACKFILL_MIN_AGE_MINUTES = WIS_DD_BACKFILL_MIN_AGE_MINUTES   # backfill leaves a worker analyzed less than this long ago to the run that analyzed them (runs can overlap; two runs must not write one worker's Datadog rows). A run the app started does no backfill
DD_BACKFILL_PER_RUN = WIS_DD_BACKFILL_PER_RUN   # analysed workers without Datadog rows for their latest analysis that one run picks up (idle runs included)
DD_ERROR_RETRY_HOURS = WIS_DD_ERROR_RETRY_HOURS   # backfill tries a worker again this long after an attempt that ended in an error (a connection error must not leave a worker without Datadog data until the next analysis; Ruben, 2026-12-09)
DD_REPLAY_MAX_VIEWS = WIS_DD_REPLAY_MAX_VIEWS   # recordings read per worker
DD_REPLAY_MIN_SECONDS = WIS_DD_REPLAY_MIN_SECONDS   # a view shorter than this is not worth a recording read
DD_REPLAY_MAX_BYTES = WIS_DD_REPLAY_MAX_MB * 1024 * 1024   # a larger recording is skipped (noted)
DD_BUDGET_SECONDS = WIS_DD_BUDGET_SECONDS   # the cell stops starting new work after this long; what is left is picked up by a later run
DD_MAX_PAGES = 20             # pages of 1,000 events per search
DD_FAST_CPM = WIS_DD_FAST_CPM # a long field typed with no pause over 5 seconds is flagged only at this many characters a minute or more (slower reads as ordinary typing; Ruben, 2026-12-07)
DD_MACHINE_SHARE = WIS_DD_MACHINE_SHARE   # machine-speed keystrokes are flagged at 50 or more AND this share of the typed keystrokes (a handful among thousands is key rollover)
DD_UNEXPLAINED_MIN = WIS_DD_UNEXPLAINED_MIN_CHARS   # characters that reached one field with no keystroke and no recorded paste (the skill's text-arrival threshold)
DD_RT_GAP_MS, DD_RT_MIN_COPY, DD_RT_SIM_HI = WIS_DD_ROUNDTRIP_GAP_SECONDS * 1000, WIS_DD_ROUNDTRIP_MIN_COPY_CHARS, WIS_DD_ROUNDTRIP_MAX_SIMILARITY   # typed round trip: the skill's window, shortest copy and similarity ceiling (llm_signals.py)
DD_VERSION = 'v6'             # raise to have every analysed worker read again
DD_API = 'https://api.datadoghq.com'
DD_APP = 'https://app.datadoghq.com'

import contextlib as _dd_contextlib, io as _dd_io, os as _dd_os, re as _dd_re, tempfile as _dd_tempfile, time as _dd_time, json as _dd_json, collections as _dd_collections
import requests as _dd_requests
import pandas as pd
_dd_t0 = _dd_time.time()
_dd_dep = wi_done_queue        # runs after the request queue is finished
_dd_tok = globals().get('DATADOG_TOKEN')
_dd_S = WI_SCHEMA
_dd_log = []

def _dd_mask(s):
    s = str(s)
    return s.replace(_dd_tok, '***') if _dd_tok else s

def _dd_left():
    return DD_BUDGET_SECONDS - (_dd_time.time() - _dd_t0)

def _dd_q(sql):
    return _wi_raw.query(sql)

def _dd_insert(table, columns, select_exprs, rows, chunk=300):
    for i in range(0, len(rows), chunk):
        _dd_q("INSERT INTO %s.%s (%s) SELECT %s FROM TABLE(FLATTEN(PARSE_JSON(%s))) f" % (_dd_S, table, columns, select_exprs, wi_sqlstr(_dd_json.dumps(rows[i:i + chunk]))))

class _DDAuth(Exception):
    pass

def _dd_call(method, url, what, **kw):
    """One Datadog request with waits on HTTP 429 (Retry-After, else 2, 4, 8 s). Returns the response; raises _DDAuth on 401/403."""
    for attempt in range(4):
        r = _dd_requests.request(method, url, timeout=120, **kw)
        if r.status_code == 429 and attempt < 3:
            try:
                wait = float(r.headers.get('Retry-After') or 0)
            except ValueError:
                wait = 0
            _dd_time.sleep(min(max(wait, 2 ** (attempt + 1)), 30))
            continue
        if r.status_code in (401, 403):
            raise _DDAuth('%s: HTTP %d %s' % (what, r.status_code, _dd_mask(r.text)[:160]))
        return r
    return r

def _dd_search(query):
    """Every event for the query in the last DD_DAYS days (at most DD_MAX_PAGES pages). Returns (events, capped)."""
    out, cursor = [], None
    for _ in range(DD_MAX_PAGES):
        body = {'filter': {'query': query, 'from': 'now-%dd' % DD_DAYS, 'to': 'now'}, 'page': {'limit': 1000}, 'sort': 'timestamp'}
        if cursor:
            body['page']['cursor'] = cursor
        r = _dd_call('POST', DD_API + '/api/v2/rum/events/search', 'events search', headers={'Authorization': 'Bearer %s' % _dd_tok, 'Content-Type': 'application/json'}, json=body)
        if r.status_code != 200:
            raise RuntimeError('events search: HTTP %d %s' % (r.status_code, _dd_mask(r.text)[:160]))
        j = r.json()
        out.extend(j.get('data') or [])
        cursor = ((j.get('meta') or {}).get('page') or {}).get('after')
        if not cursor:
            return out, False
    return out, True

_DD_TASK_RE = _dd_re.compile(r'/tasks/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})', _dd_re.I)

def _dd_views_and_pastes(uid):
    views, vcap = _dd_search('@type:view @usr.id:%s' % uid)
    pastes, pcap = _dd_search('@type:action @usr.id:%s @action.name:pastedText' % uid)
    by_view = _dd_collections.defaultdict(lambda: [0, 0])
    prow = []
    for ev in pastes:
        a = ev['attributes'].get('attributes') or {}
        v = a.get('view') or {}
        ln = (a.get('context') or {}).get('length')
        ln = int(ln) if isinstance(ln, (int, float)) else None
        m = _DD_TASK_RE.search(v.get('url_path') or '')
        by_view[v.get('id')][0] += 1
        by_view[v.get('id')][1] += ln or 0
        prow.append({'v': v.get('id'), 's': (a.get('session') or {}).get('id'), 't': m.group(1).lower() if m else None, 'at': ev['attributes'].get('timestamp'), 'n': ln})
    vrow, seen = [], set()
    for ev in views:
        a = ev['attributes'].get('attributes') or {}
        v, s = a.get('view') or {}, a.get('session') or {}
        m = _DD_TASK_RE.search(v.get('url_path') or '')
        if not m or not v.get('id') or v.get('id') in seen:
            continue
        seen.add(v['id'])
        fg = v.get('in_foreground_periods')
        fg_s = round(sum(float((p or {}).get('duration') or 0) for p in fg) / 1e9, 1) if isinstance(fg, list) else None
        vrow.append({'v': v['id'], 's': s.get('id'), 't': m.group(1).lower(), 'r': ((v.get('url_query') or {}).get('task_response_id') or None),
                     'at': ev['attributes'].get('timestamp'), 'sec': round(float(v.get('time_spent') or 0) / 1e9, 1), 'fg': fg_s,
                     'rep': bool(s.get('has_replay')), 'pn': by_view[v['id']][0] if v['id'] in by_view else 0, 'pc': by_view[v['id']][1] if v['id'] in by_view else 0})
    return vrow, prow, len(views), vcap or pcap

# ---------- replay tests (the skill's tools, loaded by the cell above) ----------
_dd_seg, _dd_typ, _dd_ad = globals().get('wi_dd_segtools'), globals().get('wi_dd_typing'), globals().get('wi_dd_arrival')
_dd_cache = {'path': None, 'records': None, 'seqs': {}}
if _dd_seg is not None and not getattr(_dd_seg, '_wi_patched', False):
    _dd_orig_records, _dd_orig_seqs = _dd_seg.records, _dd_seg.input_seqs
    def _dd_records(path):          # a recording is decoded once, not once per test
        if _dd_cache['path'] != path:
            _dd_cache['records'] = None
            _dd_cache['records'] = list(_dd_orig_records(path))
            _dd_cache['path'] = path
        return iter(_dd_cache['records'])
    def _dd_input_seqs(path):
        if path not in _dd_cache['seqs']:
            _dd_cache['seqs'][path] = {k: list(v) for k, v in _dd_orig_seqs(path).items()}
        return _dd_collections.defaultdict(list, {k: list(v) for k, v in _dd_cache['seqs'][path].items()})
    _dd_seg.records, _dd_seg.input_seqs, _dd_seg._wi_patched = _dd_records, _dd_input_seqs, True

def _dd_quiet(fn, *a, **k):
    with _dd_contextlib.redirect_stdout(_dd_io.StringIO()), _dd_contextlib.redirect_stderr(_dd_io.StringIO()):
        return fn(*a, **k)

def _dd_cc(events, fast):
    s = _dd_seg._unit_stats(events)
    o = {'read': s.get('read'), 'n_lower': s.get('n_lower'), 'fast': fast, 'keys': len(events) + fast}
    if 'base' in s:
        o['base_ms'] = round(s['base'])
    for cls, v in (s.get('ratios') or {}).items():
        o[cls] = {'ratio': round(v[0], 2), 'n': v[1], 'lo': round(v[2], 2), 'hi': round(v[3], 2)}
    return o

def _dd_typo_flags(ts, ms, cc, where, wk=None, n_rec=None):
    """The skill's anomaly lines (typing_signals.py, segtools.py). A measure under its data floor is not judged.
    Each flag carries its text and, for the app's catalog (wording step 3), 'key' and 'args': wk names the where-variant ('recording', 'across', 'one_read');
    the catalog entry is one per flag (wording step 4) and words the where-part from n_rec (none for one recording, 1 = the one recording read, more = across n_rec)."""
    f = []
    def k(code):
        return 'ddflag.%s' % code if wk else None
    if str(cc.get('read') or '').startswith('ALL-CLASSES-FLAT'):
        f.append({'code': 'flat', 'text': 'Digits, capitals and symbols are typed as fast as lowercase letters %s (digits %.2fx, capitals %.2fx, symbols %.2fx of the lowercase interval; %d lowercase keystrokes)' % (
            where, cc['digit']['ratio'], cc['UPPER']['ratio'], cc['sym']['ratio'], cc.get('n_lower') or 0),
            'key': k('flat'), 'args': {'digit': cc['digit']['ratio'], 'upper': cc['UPPER']['ratio'], 'sym': cc['sym']['ratio'], 'n_lower': int(cc.get('n_lower') or 0), 'n_rec': n_rec}})
    if (cc.get('fast') or 0) >= 50 and cc['fast'] >= DD_MACHINE_SHARE * max(cc.get('keys') or 0, 1):
        f.append({'code': 'machine_keys', 'text': '%d of %s keystrokes arrived 30 ms or less after the one before %s' % (cc['fast'], format(cc.get('keys') or 0, ','), where),
                  'key': k('machine_keys'), 'args': {'fast': int(cc['fast']), 'keys': cc.get('keys') or 0, 'n_rec': n_rec}})
    ep, ap = ts.get('n_episodes', 0), ts.get('n_appends', 0)
    if ep >= 5 and ts.get('share_len1', 0) >= 0.9:
        f.append({'code': 'one_char_fixes', 'text': '%d%% of %d typing corrections remove exactly one character %s' % (round(100 * ts['share_len1']), ep, where),
                  'key': k('one_char_fixes'), 'args': {'pct': int(round(100 * ts['share_len1'])), 'n': int(ep), 'n_rec': n_rec}})
    if ep >= 5 and ts.get('n_substitutions', 0) >= 5 and ts.get('class_mismatch_share', 0) > 0.12:
        f.append({'code': 'odd_typos', 'text': '%d%% of %d corrected typos replace a digit, capital or symbol with a lowercase letter %s' % (round(100 * ts['class_mismatch_share']), ts['n_substitutions'], where),
                  'key': k('odd_typos'), 'args': {'pct': int(round(100 * ts['class_mismatch_share'])), 'n': int(ts['n_substitutions']), 'n_rec': n_rec}})
    if ep >= 5 and ts.get('median_latency_ms', 10 ** 9) < 250:
        f.append({'code': 'fast_fixes', 'text': 'Typos are corrected a median %d ms after they are typed (%d corrections) %s' % (ts['median_latency_ms'], ep, where),
                  'key': k('fast_fixes'), 'args': {'ms': int(ts['median_latency_ms']), 'n': int(ep), 'n_rec': n_rec}})
    if ap >= 500 and (100.0 * ep / ap) < 0.2:
        f.append({'code': 'no_typos', 'text': '%d corrections in %s keystrokes %s' % (ep, format(ap, ','), where),
                  'key': k('no_typos'), 'args': {'n': int(ep), 'keys': ap, 'n_rec': n_rec}})
    if ms.get('typing_runs', 0) >= 5 and ms.get('share_flagged', 0) > 0.15:
        f.append({'code': 'mouse_while_typing', 'text': 'The mouse moves during %d of %d sustained typing runs %s' % (ms['runs_with_mouse'], ms['typing_runs'], where),
                  'key': k('mouse_while_typing'), 'args': {'runs_mouse': int(ms['runs_with_mouse']), 'runs': int(ms['typing_runs']), 'n_rec': n_rec}})
    return f

def _dd_nws(t):
    return _dd_re.sub(r'\s+', ' ', t or '').strip().lower()

def _dd_roundtrips(seqs, copies):
    """The skill's typed round trip (segtools.typed_roundtrips) on one recording: for each copy of the worker's own text out of a field (copies: [{'t': ms, 'text': str}]),
    the field whose text held the copied span at that moment; within DD_RT_GAP_MS the span is gone and a different text of similar length stands in its place, arrived
    over many small input records (typed), not in one jump (a jump is the paste log's business). Shape only."""
    import difflib
    hits, unmatched, skipped, no_input = [], 0, 0, 0
    sq = {k: sorted(seq) for k, seq in seqs.items()}
    for c in copies[:60]:
        ctxt, t0, found = _dd_nws(c['text']), c['t'], False
        if len(ctxt) < DD_RT_MIN_COPY:
            continue
        for key, seq in sq.items():
            before = [x for x in seq if x[0] <= t0 + 2000]
            if not before:
                continue
            n0 = _dd_nws(before[-1][1] or '')
            if ctxt not in n0:
                continue
            found = True
            window = [x for x in seq if t0 < x[0] <= t0 + DD_RT_GAP_MS]
            if not window:
                continue
            n1 = _dd_nws(window[-1][1] or '')
            if ctxt in n1:
                continue                            # the copied text is still there: a backup copy
            if len(n0) * len(n1) > 2.5e8:
                skipped += 1                        # too long to compare inside the time budget
                continue
            pos = n0.find(ctxt)
            parts = [n1[j1:j2] for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, n0, n1, autojunk=False).get_opcodes() if tag in ('replace', 'insert') and i2 >= pos and i1 <= pos + len(ctxt)]
            ntxt = ' '.join(x for x in parts if x).strip()
            if len(ntxt) < 0.5 * len(ctxt) or len(ntxt) > 2.0 * len(ctxt):
                continue
            steps = [abs(len(window[i][1] or '') - len(window[i - 1][1] or '')) for i in range(1, len(window))]
            typed_chars, jump = sum(d for d in steps if d <= 3), (max(steps) if steps else 0)
            sim = difflib.SequenceMatcher(None, ctxt, ntxt, autojunk=False).ratio()
            if sim > DD_RT_SIM_HI:
                continue
            hits.append({'ts': t0, 'gap_s': round((window[-1][0] - t0) / 1000, 1), 'sim': round(sim, 2), 'shape': 'polish' if sim >= 0.6 else 'rewording' if sim >= 0.35 else 'rewrite',
                         'typed': bool(typed_chars >= 0.5 * len(ntxt) and jump < 0.5 * len(ntxt)), 'typed_chars': typed_chars, 'copied': len(ctxt), 'back': len(ntxt), 'head': ctxt[:60], 'new_head': ntxt[:60]})
            break
        if not found:
            unmatched += 1
            no_input += 0 if any(seq and seq[0][0] <= t0 + 2000 for seq in sq.values()) else 1      # no field had an input record before the copy (text restored from a draft, or a field the recorder does not key)
    return {'copies': len(copies), 'no_field': unmatched, 'no_input_before': no_input, 'not_compared': skipped, 'typed': [h for h in hits if h['typed']], 'by_jump': len([h for h in hits if not h['typed']])}

def _dd_readlat(path, gated, app_ids):
    """The skill's read-latency test (segtools.readlat) on one recording, anchored to the project's gated inputs (model output). gated: {'ids': [...], 'orders': [...]} or None
    when the project's template is not derived yet. Kept: entries that began sooner after new model output appeared than a fast skim of that output takes."""
    if gated is None:
        return {'anchored': False}
    if not gated['ids'] and not gated['orders']:
        return {'anchored': True, 'gated_inputs': 0, 'fast_gated': []}
    ap, jo = path + '.anchors.json', path + '.readlat.json'
    try:
        with open(ap, 'w') as fh:
            _dd_json.dump({'gated_item_ids': gated['ids'], 'gated_orders': gated['orders'], 'app_item_ids': app_ids}, fh)
        with _dd_contextlib.redirect_stdout(_dd_io.StringIO()):
            _dd_seg.readlat('v', [path], ap, jo)
        with open(jo) as fh:
            rows = (_dd_json.load(fh).get('views') or {}).get(_dd_os.path.basename(path)) or []
    finally:
        for f in (ap, jo):
            if _dd_os.path.exists(f):
                _dd_os.remove(f)
    return {'anchored': True, 'gated_inputs': max(len(gated['ids']), len(gated['orders'])), 'entries': len(rows), 'fast_generic': len([r for r in rows if r.get('flag') == 'fast-response']),
            'fast_gated': [{'ts': r['start'], 'entered': r['entered'], 'latency_s': r['latency_s'], 'output_chars': r['gated_content'], 'skim_s': round(r['gated_content'] / _dd_seg.SKIM_RATE * 60)}
                           for r in rows if r.get('flag') == 'fast-after-gated-input']}

def _dd_read_view(path, log_pastes, rum_pastes, log_present, app_ids, gated=None, copies=None):
    """All tests on one recording. Returns (result dict, character events, machine-speed count)."""
    seqs = _dd_seg.input_seqs(path)
    # masked input (2026-12-09): the recorder can replace a field's text with asterisks (or the page's text with x's). A masked field never grows by one character,
    # so every keystroke test reads zero on it. Counted here so a zero can be told from "nothing typed".
    _mk_all = [(k, x) for k, seq in seqs.items() for _, x in seq if isinstance(x, str) and x.strip()]
    _mk_star = lambda x: set(x) == {'*'}
    _mk_x = lambda x: len(x) >= 3 and set(_dd_re.sub(r'\s+', '', x)) <= {'x', 'X'}
    mask = {'inputs': len(_mk_all), 'stars': len([1 for _, x in _mk_all if _mk_star(x)]), 'x_only': len([1 for _, x in _mk_all if _mk_x(x)]),
            'fields': len(set(k for k, _ in _mk_all)), 'masked_fields': len(set(k for k, _ in _mk_all) - set(k for k, x in _mk_all if not (_mk_star(x) or _mk_x(x))))}
    ev, fast, first_typed = [], 0, None
    for k, seq in seqs.items():
        ev.extend(_dd_seg._char_events(seq)); fast += _dd_seg._fast_count(seq)
        sq = sorted(seq)
        for i in range(1, len(sq)):
            if len(sq[i][1]) - len(sq[i - 1][1]) == 1:
                first_typed = sq[i][0] if first_typed is None else min(first_typed, sq[i][0])
                break
    ts, ms = _dd_typ.typoshape([path]), _dd_typ.mousetype([path])
    ms.pop('episodes', None); ts.pop('substitution_pairs', None)
    dr = _dd_seg.drive_view(path) or {}
    long_np = []
    for k, seq in seqs.items():
        if len(seq) >= 100:
            a = _dd_seg.analyze_field('v', k, list(seq))
            if a and a['final_chars'] >= _dd_seg.LONG_FIELD_CHARS and a['pauses_gt5s'] == 0:
                long_np.append({'chars': a['final_chars'], 'minutes': a['span_min'], 'cpm': a['chars_per_min'], 'longest_gap_s': a['longest_gap_s'], 'one_char_share': a['single_char_share'], 'ts': min(t for t, _ in seq)})
    # text arrival (the skill's authorship_delta.py): insertions of 20+ characters that match no paste in the paste log or among Datadog's paste actions (15 s window; a repeat paste within 300 s),
    # app-filled fields and app re-renders left out
    arrival = []
    if _dd_ad is not None:
        fields = {k: _dd_ad.field_delta(sorted(seq)) for k, seq in seqs.items() if str(k).startswith('fr-textarea') and len(seq) >= 2}
        _dd_ad.mark_bulk_restores(fields)
        _dd_ad.match_jumps(fields, [dict(e, used=False) for e in log_pastes], src='log')
        _dd_ad.match_jumps(fields, [dict(e, used=False) for e in rum_pastes], src='rum')
        _dd_ad.classify_unmatched(fields, {'log_present': log_present, 'rum_provided': True, 'app_field_ids': app_ids})
        for k, f in fields.items():
            un = [j for j in f['jumps'] if 'match' not in j and not j.get('kind')]
            if un:
                arrival.append({'chars': sum(j['chars'] for j in un), 'arrivals': len(un), 'typed': f['typed'], 'ts': min(j['ts'] for j in un)})
    # delete-then-retype (segtools.retype prints its findings): text deleted and typed back word for word, key by key, inside one page view
    buf = _dd_io.StringIO()
    with _dd_contextlib.redirect_stdout(buf):
        _dd_seg.retype('v', [path])
    retyped = [int(m.group(1)) for m in _dd_re.finditer(r'VERBATIM RETYPE (\d+) chars over \d+ snapshots \(typed char-by-char\)', buf.getvalue())]
    try:
        readlat = _dd_readlat(path, gated, app_ids)
    except Exception as e:
        readlat = {'anchored': False, 'error': repr(e)[:120]}
    try:
        roundtrip = _dd_roundtrips(seqs, copies or [])
    except Exception as e:
        roundtrip = {'copies': len(copies or []), 'typed': [], 'error': repr(e)[:120]}
    res = {'typoshape': ts, 'mousetype': ms, 'charclass': _dd_cc(ev, fast), 'long_no_pause': long_np, 'arrival': arrival, 'retyped': retyped, 'first_typed': first_typed, 'readlat': readlat, 'roundtrip': roundtrip, 'mask': mask,
           'drive': {k: dr.get(k) for k in ('minutes', 'clicks', 'dispatched_clicks', 'focus_hops_no_mouse', 'agent_elements', 'input_records', 'typed_records', 'reading')}}
    return res, ev, fast

_dd_masked = {'p': None}
def _dd_masked_projects():
    """Projects whose recordings have every input field masked: 2 or more recordings read (any worker) and none with a readable field. The typing tests cannot read
    them, so their views are chosen last (2026-12-09). Read once per run; the count goes to the run log."""
    if _dd_masked['p'] is None:
        try:
            _mq = _dd_q("SELECT s.PROJECT_ID AS P FROM %s.DD_REPLAY r JOIN (SELECT DISTINCT LOWER(TASK_ID) AS T, PROJECT_ID FROM %s.RESP_SCOPE) s ON s.T = LOWER(r.TASK_ID) "
                        "WHERE r.STATUS = 'ok' AND GET_PATH(TRY_PARSE_JSON(r.RESULT), 'mask.fields')::number > 0 GROUP BY 1 "
                        "HAVING COUNT(*) >= 2 AND COUNT_IF(GET_PATH(TRY_PARSE_JSON(r.RESULT), 'mask.masked_fields')::number < GET_PATH(TRY_PARSE_JSON(r.RESULT), 'mask.fields')::number) = 0" % (_dd_S, _dd_S))
            _dd_masked['p'] = set(str(x) for x in _mq['P'])
            _dd_log.append({'masked_projects': len(_dd_masked['p'])})
        except Exception as e:
            _dd_masked['p'] = set()
            _dd_log.append({'masked_projects_error': _dd_mask(repr(e))[:200]})
    return _dd_masked['p']

def _dd_ms(iso):
    try:
        return int(pd.Timestamp(iso).timestamp() * 1000)
    except Exception:
        return None

def _dd_worker(eu, uid, analysis_run):
    note, flags, pooled = [], [], {}
    notes = []      # wording step 3: each note as {'key', 'args'} for the app's catalog, in the same order as note (written to DD_WORKER.NOTES)
    def _nk(key, **args):
        notes.append({'key': key, 'args': args})
    vrow, prow, n_all, capped = _dd_views_and_pastes(uid)
    if capped:
        note.append('more than %s events: the list is cut' % format(DD_MAX_PAGES * 1000, ',')); _nk('ddnote.events_cut', max_events=DD_MAX_PAGES * 1000)
    _dd_q("DELETE FROM %s.DD_VIEWS WHERE EUID = %s" % (_dd_S, wi_sqlstr(eu)))
    _dd_q("DELETE FROM %s.DD_PASTES WHERE EUID = %s" % (_dd_S, wi_sqlstr(eu)))
    _dd_insert('DD_VIEWS', 'EUID, VIEW_ID, SESSION_ID, TASK_ID, URL_RESPONSE_ID, STARTED_AT, TIME_SPENT_S, FOREGROUND_S, HAS_REPLAY, RUM_PASTES, RUM_PASTE_CHARS, RUN_ID, FETCHED_AT',
               "%s, f.value:v::string, f.value:s::string, f.value:t::string, f.value:r::string, TRY_TO_TIMESTAMP_TZ(f.value:at::string)::TIMESTAMP_NTZ, f.value:sec::float, f.value:fg::float, f.value:rep::boolean, f.value:pn::number, f.value:pc::number, %s, SYSDATE()"
               % (wi_sqlstr(eu), wi_sqlstr(RUN_ID)), vrow)
    _dd_insert('DD_PASTES', 'EUID, VIEW_ID, SESSION_ID, TASK_ID, PASTED_AT, LENGTH, RUN_ID',
               "%s, f.value:v::string, f.value:s::string, f.value:t::string, TRY_TO_TIMESTAMP_TZ(f.value:at::string)::TIMESTAMP_NTZ, f.value:n::number, %s" % (wi_sqlstr(eu), wi_sqlstr(RUN_ID)), prow, chunk=500)
    # which recordings to read: tasks in the analysed window, tasks with strong AI-use evidence first, then the view with the most minutes of free-text edits; views of fully masked projects last
    # (the platform's timing log), then the longest. View length alone does not predict typing (2026-12-09: correlation 0.02 over 686 recordings).
    _sc = _dd_q("SELECT TASK_ID AS T, PROJECT_ID AS P FROM %s.RESP_SCOPE WHERE EUID = %s" % (_dd_S, wi_sqlstr(eu)))
    scope = set(str(x).lower() for x in _sc['T'])
    _mp = _dd_masked_projects()
    masked_t = set(str(t).lower() for t, p in zip(_sc['T'], _sc['P']) if str(p) in _mp)      # tasks of fully masked projects: read only when nothing else is left
    try:
        hot = set(str(x).lower() for x in _dd_q("SELECT DISTINCT TASK_ID AS T FROM %s.EVIDENCE WHERE EUID = %s AND CATEGORY = 'ai_use' AND TIER <= 2" % (_dd_S, wi_sqlstr(eu)))['T'])
    except Exception:
        hot = set()
    edit_min = {}      # task -> the minutes (epoch minute) in which the worker edited a free-response field
    try:
        _em = _dd_q("SELECT LOWER(s.TASK_ID) AS T, FLOOR(DATE_PART(epoch_millisecond, t.EVENT_TIME) / 60000) AS M FROM %s.TIMING t JOIN %s.RESP_SCOPE s ON s.TASK_RESPONSE_ID = t.TASK_RESPONSE_ID "
                    "JOIN %s.TEMPLATE_FIELDS f ON f.PROJECT_ID = s.PROJECT_ID AND f.ITEM_ID = t.ITEM_ID "
                    "WHERE s.EUID = %s AND t.EVENT_TYPE = 'item_modified' AND t.EVENT_TIME IS NOT NULL AND COALESCE(f.IS_FREE_RESPONSE, FALSE) AND NOT COALESCE(f.APP_FILLED, FALSE) GROUP BY 1, 2"
                    % (_dd_S, _dd_S, _dd_S, wi_sqlstr(eu)))
        for _, _er in _em.iterrows():
            edit_min.setdefault(str(_er['T']), set()).add(int(_er['M']))
    except Exception:
        edit_min = {}      # not read: the order falls back to view length
    # paste pools for the text-arrival test: the worker's paste log (lengths at the 5,000-character limit are lower bounds) and Datadog's paste actions
    try:
        _pl = _dd_q("SELECT DATE_PART(epoch_millisecond, EVENT_TIME) AS T, COALESCE(TRUE_TEXT_LENGTH, ORIGINAL_TEXT_LENGTH, TEXT_LENGTH) AS N, COALESCE(TEXT_CAPPED, FALSE) AS C FROM %s.EVENTS WHERE EUID = %s AND ACTION = 'pasted' AND EVENT_TIME IS NOT NULL" % (_dd_S, wi_sqlstr(eu)))
        log_pastes = sorted(({'ts': int(r['T']), 'len': int(r['N'] or 0), 'at_cap': bool(r['C']), 'label': ''} for _, r in _pl.iterrows()), key=lambda e: e['ts'])
    except Exception as e:
        log_pastes = []; note.append('paste log not read for the text-arrival test'); _nk('ddnote.paste_log_unread')
    rum_pastes = sorted(({'ts': _dd_ms(x['at']), 'len': x['n'] or 0, 'at_cap': x['n'] is None, 'label': ''} for x in prow if _dd_ms(x['at']) is not None), key=lambda e: e['ts'])
    try:
        _lp = _dd_q("SELECT TASK_ID AS T, BOOLOR_AGG(COALESCE(HAS_EVENT_LOG_KEY, FALSE)) AS L FROM %s.RESP_SCOPE WHERE EUID = %s GROUP BY 1" % (_dd_S, wi_sqlstr(eu)))
        log_present = {str(r['T']).lower(): bool(r['L']) for _, r in _lp.iterrows()}
    except Exception:
        log_present = {}
    try:
        app_ids = [str(x) for x in _dd_q("SELECT DISTINCT ITEM_ID AS I FROM %s.TEMPLATE_FIELDS WHERE APP_FILLED AND PROJECT_ID IN (SELECT PROJECT_ID FROM %s.RESP_SCOPE WHERE EUID = %s)" % (_dd_S, _dd_S, wi_sqlstr(eu)))['I']]
    except Exception:
        app_ids = []
    # read latency: the project's model-output inputs (GATED_INPUTS, anchor 'agent-output'; an order shared by list clones is left out), per task. A project whose template
    # is not derived yet has no entry: the test is not run on its recordings (the result says so).
    gated_by_task = {}
    try:
        _gp = _dd_q("SELECT DISTINCT LOWER(s.TASK_ID) AS T, s.PROJECT_ID AS P FROM %s.RESP_SCOPE s JOIN %s.TEMPLATE_DERIVATION d ON d.PROJECT_ID = s.PROJECT_ID AND d.STATUS LIKE 'OK%%' WHERE s.EUID = %s" % (_dd_S, _dd_S, wi_sqlstr(eu)))
        _gi = _dd_q("SELECT PROJECT_ID AS P, ITEM_ID AS I, ITEM_ORDER AS O, COALESCE(AMBIGUOUS_ORDER, FALSE) AS A FROM %s.GATED_INPUTS WHERE ANCHOR = 'agent-output' AND PROJECT_ID IN (SELECT PROJECT_ID FROM %s.RESP_SCOPE WHERE EUID = %s)" % (_dd_S, _dd_S, wi_sqlstr(eu)))
        _gby = {}
        for _, r in _gi.iterrows():
            g = _gby.setdefault(str(r['P']), {'ids': [], 'orders': []})
            if r['I'] is not None and r['I'] == r['I']:
                g['ids'].append(str(r['I']))
            if not bool(r['A']) and r['O'] is not None and r['O'] == r['O']:
                g['orders'].append(int(r['O']))
        gated_by_task = {str(r['T']): _gby.get(str(r['P']), {'ids': [], 'orders': []}) for _, r in _gp.iterrows()}
    except Exception:
        note.append('gated inputs not read: the read-latency test was not run'); _nk('ddnote.gated_unread')
    # typed round trip: copies of the worker's own text (40 characters or more, out of a field the worker writes; a copy cut at the 5,000-character limit is left out), per task
    copies_by_task = {}
    try:
        _cp = _dd_q("SELECT LOWER(e.TASK_ID) AS T, DATE_PART(epoch_millisecond, e.EVENT_TIME) AS MS, e.EVENT_TEXT AS X FROM %s.EVENTS e JOIN %s.TEMPLATE_FIELDS f ON f.PROJECT_ID = e.PROJECT_ID AND f.ITEM_ID = e.SRC_ITEM_ID "
                    "WHERE e.EUID = %s AND e.ACTION = 'copied' AND e.EVENT_TIME IS NOT NULL AND LENGTH(e.EVENT_TEXT) >= %d AND NOT COALESCE(e.TEXT_CAPPED, FALSE) AND COALESCE(f.IS_FREE_RESPONSE, FALSE) AND NOT COALESCE(f.APP_FILLED, FALSE)"
                    % (_dd_S, _dd_S, wi_sqlstr(eu), DD_RT_MIN_COPY))
        for _, r in _cp.iterrows():
            copies_by_task.setdefault(str(r['T']), []).append({'t': int(r['MS']), 'text': str(r['X'])})
    except Exception:
        note.append('copy log not read: the typed round-trip test was not run'); _nk('ddnote.copy_log_unread')
    cand = [v for v in vrow if v['rep'] and v['sec'] >= DD_REPLAY_MIN_SECONDS and v['t'] in scope]
    for v in cand:
        _vs = _dd_ms(v['at'])
        v['em'] = 0 if _vs is None else len([m for m in edit_min.get(v['t'], ()) if _vs // 60000 <= m <= (_vs + int(v['sec'] * 1000)) // 60000])
    cand.sort(key=lambda v: (1 if v['t'] in masked_t else 0, 0 if v['t'] in hot else 1, -v['em'], -v['sec']))
    first, rest, seen_t = [], [], set()
    for v in cand:
        (rest if v['t'] in seen_t else first).append(v); seen_t.add(v['t'])
    picks = (first + rest)[:DD_REPLAY_MAX_VIEWS]
    n_read, rrows, pool_ev, pool_fast, paths, runs, runs_mouse = 0, [], [], 0, [], 0, 0
    _dd_cache['seqs'].clear()
    tmp = _dd_tempfile.mkdtemp(prefix='wi_dd_%s_' % eu)
    replay_blocked = None
    if _dd_seg is None or _dd_typ is None:
        note.append('replay tools not loaded: %s' % (globals().get('WI_DD_TOOLS_ERROR') or 'unknown')); _nk('ddnote.tools_not_loaded', error='%s' % (globals().get('WI_DD_TOOLS_ERROR') or 'unknown'))
        picks = []
    for v in picks:
        if _dd_left() <= 0:
            note.append('%d of %d recordings read (time budget)' % (n_read, len(picks))); _nk('ddnote.time_budget', n=n_read, m=len(picks))
            break
        row = {'v': v['v'], 's': v['s'], 't': v['t'], 'at': v['at'], 'sec': v['sec'], 'st': 'ok', 'b': None, 'res': None, 'fl': None}
        try:
            r = _dd_call('GET', '%s/api/v2/rum/replay/sessions/%s/views/%s/segments' % (DD_API, v['s'], v['v']), 'recording', headers={'Authorization': 'Bearer %s' % _dd_tok, 'Accept-Encoding': 'deflate'})
            if r.status_code != 200:
                row['st'] = 'http %d' % r.status_code
            else:
                raw = r.content
                row['b'] = len(raw)
                if len(raw) > DD_REPLAY_MAX_BYTES:
                    row['st'] = 'too large'
                elif not raw.strip():
                    row['st'] = 'empty'
                else:
                    p = _dd_os.path.join(tmp, '%s.json' % v['v'])
                    with open(p, 'wb') as fh:
                        fh.write(raw)
                    del raw
                    _v0 = _dd_ms(v['at']) or 0
                    _cps = sorted((c for c in copies_by_task.get(v['t'], []) if _v0 - 5000 <= c['t'] <= _v0 + (v['sec'] + 60) * 1000), key=lambda c: c['t'])
                    res, ev, fast = _dd_quiet(_dd_read_view, p, log_pastes, rum_pastes, log_present.get(v['t']), app_ids, gated_by_task.get(v['t']), _cps)
                    vf = _dd_typo_flags(res['typoshape'], res['mousetype'], res['charclass'], 'in this recording', 'recording')      # the app drops "in this recording" when it lists a recording
                    if res['drive'].get('reading') == 'DRIVING SHOWN':
                        vf.append({'code': 'agent_driving', 'text': '%d clicks were dispatched by a program, not a pointer (%d clicks in the recording)' % (res['drive'].get('dispatched_clicks') or 0, res['drive'].get('clicks') or 0),
                                   'key': 'ddflag.agent_driving.recording', 'args': {'dispatched': int(res['drive'].get('dispatched_clicks') or 0), 'clicks': int(res['drive'].get('clicks') or 0)}})
                    for x in vf:
                        x['ts'] = res.get('first_typed')
                    for ln in res['long_no_pause']:
                        if ln['cpm'] >= DD_FAST_CPM:
                            vf.append({'code': 'long_no_pause', 'ts': ln['ts'], 'text': '%s characters at %s characters/minute with no long pauses' % (format(ln['chars'], ','), format(int(ln['cpm']), ',')),
                                       'key': 'ddflag.long_no_pause.recording', 'args': {'chars': ln['chars'], 'cpm': int(ln['cpm'])}})
                    for ar in res['arrival']:
                        if ar['chars'] >= DD_UNEXPLAINED_MIN:
                            vf.append({'code': 'unexplained', 'ts': ar['ts'], 'text': '%s characters appeared in a field without typing or a recorded paste (%s; %s characters typed in the field)' % (
                                format(ar['chars'], ','), '1 arrival' if ar['arrivals'] == 1 else '%d arrivals' % ar['arrivals'], format(ar['typed'], ',')),
                                'key': 'ddflag.unexplained.recording', 'args': {'chars': ar['chars'], 'arrivals': ar['arrivals'], 'typed': ar['typed']}})
                    for n in res['retyped']:
                        vf.append({'code': 'retype', 'ts': res.get('first_typed'), 'text': '%s characters were deleted and typed back word for word' % format(n, ','),
                                   'key': 'ddflag.retype.recording', 'args': {'chars': n}})
                    for fg in (res['readlat'].get('fast_gated') or []):
                        vf.append({'code': 'fast_after_output', 'ts': fg['ts'], 'text': '%s characters were entered %d seconds after %s characters of model output appeared (a fast skim of that output takes %d seconds)' % (
                            format(fg['entered'], ','), round(fg['latency_s']), format(fg['output_chars'], ','), fg['skim_s']),
                            'key': 'ddflag.fast_after_output.recording', 'args': {'entered': fg['entered'], 'latency_s': int(round(fg['latency_s'])), 'output_chars': fg['output_chars'], 'skim_s': int(fg['skim_s'])}})
                    for rt in (res['roundtrip'].get('typed') or []):
                        vf.append({'code': 'typed_roundtrip', 'ts': rt['ts'], 'text': "%s characters of the worker's own text were copied out of a field and a different version (%s) was typed in their place %d seconds later" % (
                            format(rt['copied'], ','), rt['shape'], round(rt['gap_s'])),
                            'key': 'ddflag.typed_roundtrip.recording', 'args': {'copied': rt['copied'], 'shape': '%s' % (rt['shape'],), 'gap_s': int(round(rt['gap_s']))}})
                    row['res'], row['fl'] = _dd_json.dumps(res), _dd_json.dumps(vf)
                    pool_ev.extend(ev); pool_fast += fast; paths.append(p)
                    runs += res['mousetype'].get('typing_runs', 0); runs_mouse += res['mousetype'].get('runs_with_mouse', 0)
                    n_read += 1
                    _dd_os.remove(p)
        except _DDAuth as e:
            replay_blocked = str(e)
            break
        except Exception as e:
            row['st'] = 'error: ' + _dd_mask(repr(e))[:200]
        rrows.append(row)
    if replay_blocked:
        note.append('recordings not readable with this token (%s)' % replay_blocked[:120]); _nk('ddnote.token_refused', error=replay_blocked[:120])
    if paths:
        ts = _dd_quiet(_dd_typ.typoshape, paths)        # pooled over the read recordings (input sequences are cached; the files are gone)
        ts.pop('substitution_pairs', None)
        ms = {'typing_runs': runs, 'runs_with_mouse': runs_mouse}
        if runs:
            ms['share_flagged'] = round(runs_mouse / runs, 2)
        cc = _dd_cc(pool_ev, pool_fast)
        pooled = {'recordings': n_read, 'typoshape': ts, 'mousetype': ms, 'charclass': cc}
        flags = _dd_typo_flags(ts, ms, cc, 'across %d recordings' % n_read if n_read > 1 else 'in the one recording read', 'across' if n_read > 1 else 'one_read', n_read)
        per = _dd_collections.Counter()
        for row in rrows:
            for x in _dd_json.loads(row['fl'] or '[]'):
                per[x['code']] += 1
        if per.get('agent_driving'):
            flags.append({'code': 'agent_driving', 'text': 'A program, not a pointer, dispatched clicks in %d of %d recordings' % (per['agent_driving'], n_read),
                          'key': 'ddflag.agent_driving.pooled', 'args': {'n': per['agent_driving'], 'n_rec': n_read}})
        if per.get('long_no_pause'):
            flags.append({'code': 'long_no_pause', 'text': '%s typed at %d characters/minute or more with no long pauses' % ('1 long field was' if per['long_no_pause'] == 1 else '%d long fields were' % per['long_no_pause'], DD_FAST_CPM),
                          'key': 'ddflag.long_no_pause.pooled', 'args': {'n': per['long_no_pause'], 'cpm': int(DD_FAST_CPM)}})
        if per.get('unexplained', 0) >= 2:      # the skill asks for a pattern, not one chunk (one chunk fits drag-and-drop or autofill)
            flags.append({'code': 'unexplained', 'text': 'Text appeared without typing or a recorded paste in %d fields (%d characters or more each)' % (per['unexplained'], DD_UNEXPLAINED_MIN),
                          'key': 'ddflag.unexplained.pooled', 'args': {'n': per['unexplained'], 'min_chars': int(DD_UNEXPLAINED_MIN)}})
        if per.get('retype'):
            flags.append({'code': 'retype', 'text': 'Text was deleted and typed back word for word %s' % ('once' if per['retype'] == 1 else '%d times' % per['retype']),
                          'key': 'ddflag.retype.pooled', 'args': {'n': per['retype']}})
        if per.get('fast_after_output'):
            flags.append({'code': 'fast_after_output', 'text': 'Text was entered sooner after new model output appeared than the output could be skimmed (%s)' % ('once' if per['fast_after_output'] == 1 else '%d times' % per['fast_after_output']),
                          'key': 'ddflag.fast_after_output.pooled', 'args': {'n': per['fast_after_output']}})
        if per.get('typed_roundtrip'):
            flags.append({'code': 'typed_roundtrip', 'text': "The worker's own text was copied out of a field and a different version typed back %s" % ('once' if per['typed_roundtrip'] == 1 else '%d times' % per['typed_roundtrip']),
                          'key': 'ddflag.typed_roundtrip.pooled', 'args': {'n': per['typed_roundtrip']}})
        if per.get('flat') and not any(x['code'] == 'flat' for x in flags):
            flags.append({'code': 'flat_some', 'text': 'Digits, capitals and symbols are typed as fast as lowercase letters in %d of %d recordings' % (per['flat'], n_read),
                          'key': 'ddflag.flat_some', 'args': {'n': per['flat'], 'n_rec': n_read}})
    _dd_cache['seqs'].clear(); _dd_cache['records'] = None; _dd_cache['path'] = None
    _dd_q("DELETE FROM %s.DD_REPLAY WHERE EUID = %s" % (_dd_S, wi_sqlstr(eu)))
    _dd_insert('DD_REPLAY', 'EUID, VIEW_ID, SESSION_ID, TASK_ID, STARTED_AT, TIME_SPENT_S, STATUS, BYTES, RESULT, FLAGS, RUN_ID, FETCHED_AT',
               "%s, f.value:v::string, f.value:s::string, f.value:t::string, TRY_TO_TIMESTAMP_TZ(f.value:at::string)::TIMESTAMP_NTZ, f.value:sec::float, f.value:st::string, f.value:b::number, f.value:res::string, f.value:fl::string, %s, SYSDATE()"
               % (wi_sqlstr(eu), wi_sqlstr(RUN_ID)), rrows, chunk=5)
    _dd_q("DELETE FROM %s.DD_WORKER WHERE EUID = %s" % (_dd_S, wi_sqlstr(eu)))
    _dd_q("INSERT INTO %s.DD_WORKER (EUID, USER_ID, STATUS, NOTE, NOTES, VIEWS, TASK_VIEWS, PASTES, REPLAY_CANDIDATES, REPLAY_READ, POOLED, FLAGS, ANALYSIS_RUN_ID, RUN_ID, FETCHED_AT) SELECT %s, %s, 'ok', %s, %s, %d, %d, %d, %d, %d, %s, %s, %s, %s, SYSDATE()" % (
        _dd_S, wi_sqlstr(eu), wi_sqlstr(uid), wi_sqlstr('; '.join(note)), wi_sqlstr(_dd_json.dumps(notes)), n_all, len(vrow), len(prow), len(cand), n_read, wi_sqlstr(_dd_json.dumps(pooled)), wi_sqlstr(_dd_json.dumps(flags)), wi_sqlstr(analysis_run), wi_sqlstr(RUN_ID)))
    return {'euid': eu, 'views': n_all, 'task_views': len(vrow), 'pastes': len(prow), 'candidates': len(cand), 'read': n_read, 'flags': [x['code'] for x in flags], 'note': '; '.join(note)}

try:
    _dd_q("CREATE TABLE IF NOT EXISTS %s.DD_VIEWS (EUID STRING, VIEW_ID STRING, SESSION_ID STRING, TASK_ID STRING, URL_RESPONSE_ID STRING, STARTED_AT TIMESTAMP_NTZ, TIME_SPENT_S FLOAT, FOREGROUND_S FLOAT, HAS_REPLAY BOOLEAN, RUM_PASTES NUMBER, RUM_PASTE_CHARS NUMBER, RUN_ID STRING, FETCHED_AT TIMESTAMP_NTZ)" % _dd_S)
    _dd_q("CREATE TABLE IF NOT EXISTS %s.DD_PASTES (EUID STRING, VIEW_ID STRING, SESSION_ID STRING, TASK_ID STRING, PASTED_AT TIMESTAMP_NTZ, LENGTH NUMBER, RUN_ID STRING)" % _dd_S)
    _dd_q("CREATE TABLE IF NOT EXISTS %s.DD_REPLAY (EUID STRING, VIEW_ID STRING, SESSION_ID STRING, TASK_ID STRING, STARTED_AT TIMESTAMP_NTZ, TIME_SPENT_S FLOAT, STATUS STRING, BYTES NUMBER, RESULT STRING, FLAGS STRING, RUN_ID STRING, FETCHED_AT TIMESTAMP_NTZ)" % _dd_S)
    _dd_q("CREATE TABLE IF NOT EXISTS %s.DD_WORKER (EUID STRING, USER_ID STRING, STATUS STRING, NOTE STRING, VIEWS NUMBER, TASK_VIEWS NUMBER, PASTES NUMBER, REPLAY_CANDIDATES NUMBER, REPLAY_READ NUMBER, POOLED STRING, FLAGS STRING, ANALYSIS_RUN_ID STRING, RUN_ID STRING, FETCHED_AT TIMESTAMP_NTZ)" % _dd_S)
    _dd_q("CREATE TABLE IF NOT EXISTS %s.DD_RUN_LOG (RUN_ID STRING, AT TIMESTAMP_NTZ, SECONDS FLOAT, RESULT STRING)" % _dd_S)
    if not len(_dd_q("SELECT 1 FROM HEX_DATA.INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = '__WORKER_INVESTIGATION' AND TABLE_NAME = 'DD_WORKER' AND COLUMN_NAME = 'NOTES'")):
        _dd_q("ALTER TABLE %s.DD_WORKER ADD COLUMN NOTES STRING" % _dd_S)      # (Hex's SQL parser rejects ADD COLUMN IF NOT EXISTS) wording step 3: NOTE as JSON [{key, args}] for the app's catalog (NULL on error rows)
    if not DD_ENABLED:
        _dd_log.append({'skipped': 'DD_ENABLED is False'})
    elif not _dd_tok:
        _dd_log.append({'skipped': 'no DATADOG_TOKEN project secret'})
    else:
        _dd_w = _dd_q("SELECT w.EUID AS E, w.USER_ID AS U, w.LAST_RUN_ID AS R, IFF(w.EUID IN (%s), 0, 1) AS BACKFILL FROM %s.WORKERS_ANALYSED w LEFT JOIN %s.DD_WORKER d ON d.EUID = w.EUID "
                      "WHERE w.EUID IN (%s) OR (%s AND w.LAST_RUN_AT < DATEADD('minute', -%d, SYSDATE()) AND (d.EUID IS NULL OR COALESCE(d.ANALYSIS_RUN_ID, '') <> COALESCE(w.LAST_RUN_ID, '') || '|%s' OR (d.STATUS = 'error' AND d.FETCHED_AT < DATEADD('hour', -%d, SYSDATE())))) ORDER BY BACKFILL, w.LAST_RUN_AT DESC"
                      % (WI_EU_LIST, _dd_S, _dd_S, WI_EU_LIST, 'FALSE' if WI_DISPATCHED else 'TRUE', DD_BACKFILL_MIN_AGE_MINUTES, DD_VERSION, DD_ERROR_RETRY_HOURS))
        _dd_n_back = 0
        for _, _dd_r in _dd_w.iterrows():
            if int(_dd_r['BACKFILL']):
                if _dd_n_back >= DD_BACKFILL_PER_RUN:
                    continue
                _dd_n_back += 1
            if _dd_left() <= 0:
                _dd_log.append({'stopped': 'time budget', 'at_worker': _dd_r['E']})
                break
            try:
                _dd_run_of = ('' if _dd_r['R'] is None or _dd_r['R'] != _dd_r['R'] else str(_dd_r['R'])) + '|' + DD_VERSION
                _dd_log.append(_dd_worker(str(_dd_r['E']), str(_dd_r['U']), _dd_run_of))
            except _DDAuth as _dd_e:
                _dd_log.append({'stopped': 'Datadog refused the token: %s' % str(_dd_e)[:200]})
                break
            except Exception as _dd_e:
                _dd_log.append({'euid': _dd_r['E'], 'error': _dd_mask(repr(_dd_e))[:300]})
                try:        # recorded, so a worker that fails is not tried again on every run (only after DD_ERROR_RETRY_HOURS, or the next analysis)
                    _dd_q("DELETE FROM %s.DD_WORKER WHERE EUID = %s" % (_dd_S, wi_sqlstr(str(_dd_r['E']))))
                    _dd_q("INSERT INTO %s.DD_WORKER (EUID, USER_ID, STATUS, NOTE, ANALYSIS_RUN_ID, RUN_ID, FETCHED_AT) SELECT %s, %s, 'error', %s, %s, %s, SYSDATE()" % (
                        _dd_S, wi_sqlstr(str(_dd_r['E'])), wi_sqlstr(str(_dd_r['U'])), wi_sqlstr(_dd_mask(repr(_dd_e))[:300]), wi_sqlstr(_dd_run_of), wi_sqlstr(RUN_ID)))
                except Exception:
                    pass
except Exception as _dd_e2:
    _dd_log.append({'error': _dd_mask(repr(_dd_e2))[:300]})
try:
    _dd_q("INSERT INTO %s.DD_RUN_LOG SELECT %s, SYSDATE(), %s, %s" % (_dd_S, wi_sqlstr(RUN_ID), repr(round(_dd_time.time() - _dd_t0, 1)), wi_sqlstr(_dd_mask(_dd_json.dumps(_dd_log)))))
except Exception as _dd_e3:
    print('datadog log not written:', _dd_mask(repr(_dd_e3))[:200])
print('datadog: %d workers, %.0f s' % (len([x for x in _dd_log if 'euid' in x]), _dd_time.time() - _dd_t0))
wi_done_datadog = RUN_ID
