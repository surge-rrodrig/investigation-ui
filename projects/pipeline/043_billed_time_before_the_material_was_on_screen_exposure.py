# Cell 43: Billed time before the material was on screen (exposure)
# type CODE, cellId 5a8d3c2f-7b1e-4d09-8c64-2e9f0b1a3d01

# BILLED TIME BEFORE THE MATERIAL WAS ON SCREEN (the skill's route 2; parity item 48). No model call. For each analysed worker with Datadog rows:
# every task with one time report placed on it by the alignment (TIME_UNITS, GATE 'response', the report covers that one task) gets a billed window that ends at the
# submission (end-anchored: the report's minutes counted back from the end of the task window, never before its start). The task's own material is the text
# of its task data and, for a review task, of the response under review (plain runs of 60 to 120 characters, up to 16 per task). The task's page views are read in time order with the skill's readability.py (embedded unchanged) until the material is first on screen;
# the minutes between the start of the billed window and that moment are billed time in which the material could not have been read.
# The skill's four guards, and how each is decided here (GUARDS column):
#   alignment     the report was placed on this task by the alignment, not by the fallback: true by selection;
#   coverage      the worker's recording coverage is normal: EX_COVERAGE_MIN of their tasks submitted in the retention period have a page view, and every view of this
#                 task up to the exposure has a recording that was read; a view where nothing scrolled and the material is below the first screen is unknown, not judged;
#   availability  availability anchors come first: the project has no download or link-click input (GATED_INPUTS) and the worker clicked no task-data link (the platform
#                 stores a count, no times), so the material is on the page and nowhere else the platform knows of;
#   activity      nothing was typed in the recordings and nothing is in the paste log before the exposure (work before it means the time was not empty);
#   familiarity   no sanctioned prior familiarity (reuse rules, earlier tasks of a series): NOT decided here, the reviewer confirms it.
# In the worker's favor throughout: the material counts as on screen from the moment it appears, from the first scroll of any pane, and at load when it sits in the first screen.
# Tables: DD_EXPOSURE (one row per task judged, every status), DD_EXPOSURE_WORKER (one row per worker). Runs on idle runs too, within EX_BUDGET_SECONDS; a worker whose
# tasks were not all read is continued by the next run. Never fails the run.
EX_ENABLED = True
EX_VERSION = 'v4'              # raise to have every worker judged again
EX_MIN_MINUTES = WIS_EX_MIN_MINUTES   # billed minutes before the exposure that make a row a finding (the skill's banked cases start at 21)
EX_BUDGET_SECONDS = WIS_EX_BUDGET_SECONDS
EX_WORKERS_PER_RUN = WIS_EX_WORKERS_PER_RUN
EX_FETCH_PER_WORKER = WIS_EX_FETCH_PER_WORKER   # recordings fetched per worker per run
EX_VIEWS_PER_TASK = WIS_EX_VIEWS_PER_TASK   # a task with more views to read than this is left unresolved
EX_COVERAGE_MIN = WIS_EX_COVERAGE_MIN
EX_RETENTION_DAYS = WIS_EX_RETENTION_DAYS   # Datadog keeps recordings about 30 days
EX_MAX_BYTES = WIS_DD_REPLAY_MAX_MB * 1024 * 1024
import base64 as _ex_b64, zlib as _ex_zlib, os as _ex_os, sys as _ex_sys, tempfile as _ex_tempfile, importlib as _ex_importlib, json as _ex_json, re as _ex_re, time as _ex_time, contextlib as _ex_ctx, io as _ex_io
import pandas as pd
_ex_dep = wi_done_gated        # runs after the Datadog and gated-input steps
_ex_t0 = _ex_time.time()
_ex_log = []
_EX_FILE = '''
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
'''

def _ex_left():
    return EX_BUDGET_SECONDS - (_ex_time.time() - _ex_t0)

def _ex_ts(x):
    """Epoch seconds of a UTC timestamp from the warehouse (naive = UTC); None for a missing value."""
    if x is None or x != x:
        return None
    t = pd.Timestamp(x)
    return (t.tz_localize('UTC') if t.tzinfo is None else t.tz_convert('UTC')).timestamp()

def _ex_iso(sec):
    return None if sec is None else pd.Timestamp(sec, unit='s').strftime('%Y-%m-%d %H:%M:%S')

_EX_PLAIN = _ex_re.compile(r"[A-Za-z0-9 ,.;:'\"?!%$()-]{60,}")
EX_NEEDLES_MAX = 16            # pieces of material text tried per task
EX_MATERIAL_MIN = WIS_EX_MATERIAL_MIN_CHARS   # characters of text a task must carry to count as material-bearing
_EX_UUID = _ex_re.compile(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$')

def _ex_parent(data):
    """The response a review task points at (task data key 'task_response_id'), or None."""
    try:
        d = _ex_json.loads(data) if isinstance(data, str) else (data or {})
    except Exception:
        return None
    if isinstance(d, dict):
        for k, v in d.items():
            if 'task_response_id' in str(k).lower() and isinstance(v, str) and _EX_UUID.match(v.strip().lower()):
                return v.strip().lower()
    return None

def _ex_needles(data, extra=None):
    """Pieces of the task's own text to look for in a recording, longest first, at most EX_NEEDLES_MAX: plain runs of 60 to 120 characters (no markup characters, inside one
    line, at least 6 different words) from the text values of the task data, values nested in lists, objects and JSON text included, and from `extra` (the texts of the
    response under review). Rendered markdown splits a line at every bold, link and code span, so a run has to sit between two of them. [] when the task carries under
    EX_MATERIAL_MIN characters of text."""
    try:
        d = _ex_json.loads(data) if isinstance(data, str) else (data or {})
    except Exception:
        d = {}
    vals, seen = [], set()
    def walk(k, v, depth=0):
        if isinstance(v, str):
            t = v.strip()
            if '(internal)' in str(k) or len(t) < 60 or t.startswith(('http://', 'https://')) or t in seen:
                return
            if t[0] in '{[' and depth < 3:
                try:
                    return walk(k, _ex_json.loads(t), depth + 1)
                except Exception:
                    pass
            seen.add(t)
            vals.append(t)
        elif isinstance(v, dict):
            for kk, vv in v.items(): walk(kk, vv, depth)
        elif isinstance(v, list):
            for vv in v: walk(k, vv, depth)
    walk('', d)
    for x in (extra or []):
        walk('', x)
    if sum(len(v) for v in vals) < EX_MATERIAL_MIN:
        return []
    per = []
    for v in sorted(vals, key=len, reverse=True)[:40]:
        text = _ex_re.sub(r'<[^>]+>', '\n', v[:60000])
        runs = [m.group(0).strip() for line in text.split('\n') for m in _EX_PLAIN.finditer(_ex_re.sub(r'[ \t]+', ' ', line))]
        runs = sorted(set(r[:120] for r in runs if len(r) >= 60 and len(set(r.lower().split())) >= 6), key=len, reverse=True)
        if runs:
            per.append(runs[:3])
    out = []
    for i in range(3):                              # one piece from every value before a second from any
        for runs in per:
            if i < len(runs) and runs[i] not in out:
                out.append(runs[i])
    return out[:EX_NEEDLES_MAX]

_ex_txt = {'p': None, 'snap': '', 'muts': []}

def _ex_found(rd, path, needles):
    """The needles that are in this recording, those in the first snapshot first (the recording's text is read once per recording)."""
    if _ex_txt['p'] != path:
        evs = rd.load_events(path)
        _ex_txt.update(p=path, snap=rd._norm(rd.snapshot_text(evs)), muts=[rd._norm(t) for _, t in rd.mutation_texts(evs) if t and len(t) >= 60])
    snap, muts = _ex_txt['snap'], _ex_txt['muts']
    a = [n for n in needles if rd._norm(n)[:120] in snap]
    b = [n for n in needles if n not in a and any(rd._norm(n)[:80] in t for t in muts)]
    return a + b

# Wording step 3: how the material came on screen, as a code beside the HOW text (DD_EXPOSURE.HOW_CODE; the app words it from the catalog, exposure.how.<code>).
_EX_HOW_CODE = {'a pane was scrolled': 'pane_scrolled', 'at load': 'at_load', 'scrolled into view': 'scrolled_into_view', 'the material appeared on the page': 'appeared',
                'never on screen in any page view': 'never'}

def _ex_view(rd, path, needles):
    """Exposure of the material in one recording: ('exposed', seconds, how) | ('not_exposed', None, why) | ('unknown', None, why) | ('absent', None, why); plus the first input (seconds).
    Up to three pieces found in the recording are placed; the earliest exposure counts (in the worker's favor)."""
    try:
        found = _ex_found(rd, path, needles)[:3]
    except Exception:
        found = []
    best, fin = None, None
    rank = {'exposed': 0, 'unknown': 1, 'not_exposed': 2}
    for nd in (found or needles[:1]):
        with _ex_ctx.redirect_stdout(_ex_io.StringIO()), _ex_ctx.redirect_stderr(_ex_io.StringIO()):
            a = rd.analyze(path, nd)
        if str(a.get('status') or '').startswith('UNRESOLVED'):
            return ('unknown', None, 'the recording has no readable events'), None
        fin = a.get('first_input_s')
        m = a.get('material') or {}
        panes = [p.get('first_scroll_s') for p in (a.get('panes') or []) if p.get('first_scroll_s') is not None]
        res = None
        if m.get('found') == 'snapshot':
            s = m.get('band_first_exposed_s') if m.get('exposed_at_all') else None
            if panes and (s is None or min(panes) < s):
                res = ('exposed', max(min(panes), 0.0), 'a pane was scrolled')
            elif s is not None:
                res = ('exposed', float(s), 'at load' if s == 0 else 'scrolled into view')
            elif not (a.get('n_scrolls') or 0):
                res = ('unknown', None, 'nothing was scrolled and the material is below the first screen')
            else:
                res = ('not_exposed', None, 'the page was scrolled but never as far as the material')
        elif m.get('found') == 'mutation':
            res = ('exposed', float(m.get('appeared_s') or 0), 'the material appeared on the page')
        if res is not None and (best is None or (rank[res[0]], res[1] or 0) < (rank[best[0]], best[1] or 0)):
            best = res
    return (best or ('absent', None, 'the material text is not in this recording')), fin

def _ex_judge(u, views, fetch, guards0):
    """One task. u: dict(bs, we, minutes, links_clicked, first_event); views: list of dict(v, s, at, sec, rep) in time order; fetch(view) -> path or (None, reason).
    Returns the row fields (status, reason, exposed_at, minutes_before, view, guards, views_read)."""
    g = dict(guards0); g['alignment'] = True
    exp, exp_view, inputs, n_read, how = None, None, [], 0, None
    if not views:
        return {'status': 'unresolved', 'reason': 'no page view of this task in the retention period', 'guards': g, 'views_read': 0}
    for v in views:
        if v['at'] > u['we']:
            break                                   # opened after the submission: not part of the work
        if n_read >= EX_VIEWS_PER_TASK:
            return {'status': 'unresolved', 'reason': 'more than %d page views to read' % EX_VIEWS_PER_TASK, 'guards': g, 'views_read': n_read}
        if not v['rep']:
            return {'status': 'unresolved', 'reason': 'a page view before the exposure has no recording', 'guards': g, 'views_read': n_read}
        got = fetch(v)
        if got is None:
            return None                             # out of budget or fetch cap: the task is left for the next run
        path, why = got
        if path is None:
            return {'status': 'unresolved', 'reason': 'a recording could not be read (%s)' % why, 'guards': g, 'views_read': n_read}
        (st, s, how), fin = _ex_view(u['rd'], path, u['needles'])
        n_read += 1
        if fin is not None:
            inputs.append(v['at'] + fin)
        if st in ('unknown', 'absent'):
            return {'status': 'unresolved', 'reason': how, 'guards': g, 'views_read': n_read}
        if st == 'exposed':
            exp, exp_view = v['at'] + s, v
            break
    if not n_read:
        return {'status': 'unresolved', 'reason': 'no page view of this task before its submission', 'guards': g, 'views_read': 0}
    if exp is None:
        how = 'never on screen in any page view'
    if exp is not None and exp <= u['bs']:
        return {'status': 'seen_before', 'reason': 'the material was on screen before the billed window began', 'exposed_at': exp, 'view': exp_view, 'guards': g, 'views_read': n_read, 'how': how}
    end = min(exp, u['we']) if exp is not None else u['we']
    mins = round((end - u['bs']) / 60.0, 1)
    acts = [t for t in inputs + ([u['first_event']] if u.get('first_event') is not None else []) if t is not None]
    g['activity'] = not (acts and min(acts) < end - 60)
    g['availability'] = bool(g.get('availability')) and not (u.get('links_clicked') or 0)
    out = {'exposed_at': exp, 'minutes_before': mins, 'view': exp_view or views[0], 'guards': g, 'views_read': n_read, 'how': how}
    if mins < EX_MIN_MINUTES:
        return dict(out, status='below', reason='under %d minutes' % EX_MIN_MINUTES)
    failed = [k for k in ('coverage', 'availability', 'activity') if not g.get(k)]
    if failed:
        return dict(out, status='context', reason='guard not met: ' + ', '.join(failed))
    return dict(out, status='finding', reason='')

def _ex_worker(rd, eu, key):
    S = WI_SCHEMA
    q = _wi_raw.query
    units = q("SELECT TASK_RESPONSE_ID AS R, ANY_VALUE(TASK_ID) AS T, ANY_VALUE(PROJECT_ID) AS P, ANY_VALUE(PROJECT_NAME) AS PN, SUM(MINUTES) AS M, MIN(WINDOW_START) AS WS, MAX(WINDOW_END) AS WE "
              "FROM %s.TIME_UNITS WHERE EUID = %s AND GATE = 'response' AND COVERABLE_TASKS = 1 AND NOT COALESCE(ADMIN_ENTERED, FALSE) AND TASK_RESPONSE_ID IS NOT NULL AND WINDOW_START IS NOT NULL AND WINDOW_END IS NOT NULL "
              "GROUP BY 1 HAVING SUM(MINUTES) >= %d AND MAX(WINDOW_END) >= DATEADD(day, -%d, SYSDATE())" % (S, wi_sqlstr(eu), EX_MIN_MINUTES, EX_RETENTION_DAYS))
    done = set(str(x) for x in q("SELECT TASK_RESPONSE_ID AS R FROM %s.DD_EXPOSURE WHERE EUID = %s AND ANALYSIS_RUN_ID = %s" % (S, wi_sqlstr(eu), wi_sqlstr(key)))['R'])
    cov = q("SELECT COUNT(DISTINCT s.TASK_ID) AS N, COUNT(DISTINCT IFF(d.TASK_ID IS NOT NULL, s.TASK_ID, NULL)) AS V FROM %s.RESP_SCOPE s LEFT JOIN %s.DD_VIEWS d ON d.EUID = s.EUID AND LOWER(d.TASK_ID) = LOWER(s.TASK_ID) "
            "WHERE s.EUID = %s AND s.RESPONSE_COMPLETED_AT >= DATEADD(day, -%d, SYSDATE())" % (S, S, wi_sqlstr(eu), EX_RETENTION_DAYS - 1)).iloc[0]
    coverage = (float(cov['V']) / float(cov['N'])) if cov['N'] else None
    todo = [r for _, r in units.iterrows() if str(r['R']) not in done]
    rep = {'euid': eu, 'units': len(units), 'already': len(done), 'coverage': None if coverage is None else round(coverage, 2), 'judged': 0, 'findings': 0, 'left': 0}
    rows = []
    if todo:
        rin = ', '.join(wi_sqlstr(str(r['R'])) for r in todo)
        tin = ', '.join(wi_sqlstr(str(r['T'])) for r in todo)
        pin = ', '.join(sorted(set(wi_sqlstr(str(r['P'])) for r in todo)))
        _der = q("SELECT PROJECT_ID AS P, DOWNLOAD_N AS D, LINK_CLICK_N AS L, STATUS AS ST FROM %s.TEMPLATE_DERIVATION WHERE PROJECT_ID IN (%s)" % (S, pin))
        der = {str(r['P']): (int(r['D'] or 0) + int(r['L'] or 0)) for _, r in _der.iterrows() if str(r['ST']).startswith('OK')}
        der_seen = set(str(x) for x in _der['P'])
        data = {str(r['T']).lower(): r['D'] for _, r in q("SELECT ID AS T, LEFT(TO_VARCHAR(DATA), 400000) AS D FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASKS WHERE ID IN (%s)" % tin).iterrows()}
        par = {t: _ex_parent(d) for t, d in data.items()}
        ptxt = {}
        if any(par.values()):
            for _, r in q("SELECT LOWER(TASK_RESPONSE_ID) AS R, LEFT(TEXT, 200000) AS X FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.ITEM_RESPONSES WHERE TASK_RESPONSE_ID IN (%s) AND CREATED_AT >= DATEADD('day', -200, CURRENT_TIMESTAMP()) "
                          "AND DELETED_AT IS NULL AND LENGTH(TEXT) >= 60 QUALIFY ROW_NUMBER() OVER (PARTITION BY TASK_RESPONSE_ID ORDER BY LENGTH(TEXT) DESC) <= 8" % ', '.join(sorted(set(wi_sqlstr(x) for x in par.values() if x)))).iterrows():
                ptxt.setdefault(str(r['R']), []).append(r['X'])
        meta = {str(r['R']): r['C'] for _, r in q("SELECT ID AS R, TRY_TO_NUMBER(TO_VARCHAR(METADATA:taskDataLinksClicked)) AS C FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASK_RESPONSES WHERE ID IN (%s)" % rin).iterrows()}
        ev = {str(r['R']): _ex_ts(r['T']) for _, r in q("SELECT s.TASK_RESPONSE_ID AS R, MIN(e.EVENT_TIME) AS T FROM %s.RESP_SCOPE s JOIN %s.EVENTS e ON e.TASK_RESPONSE_ID IN (s.TASK_RESPONSE_ID, s.ROOT_RESPONSE_ID, s.LOG_SOURCE_RESPONSE_ID) "
                                                         "WHERE s.TASK_RESPONSE_ID IN (%s) GROUP BY 1" % (S, S, rin)).iterrows()}
        vw = q("SELECT VIEW_ID AS V, SESSION_ID AS S, LOWER(TASK_ID) AS T, STARTED_AT AS A, TIME_SPENT_S AS SEC, COALESCE(HAS_REPLAY, FALSE) AS REP FROM %s.DD_VIEWS WHERE EUID = %s AND LOWER(TASK_ID) IN (%s) ORDER BY STARTED_AT" % (S, wi_sqlstr(eu), tin.lower()))
        by_task = {}
        for _, r in vw.iterrows():
            by_task.setdefault(str(r['T']), []).append({'v': str(r['V']), 's': str(r['S']), 'at': _ex_ts(r['A']), 'sec': float(r['SEC'] or 0), 'rep': bool(r['REP'])})
        tmp = _ex_tempfile.mkdtemp(prefix='wi_ex_%s_' % eu)
        state = {'n': 0}
        def fetch(v):
            if _ex_left() <= 0 or state['n'] >= EX_FETCH_PER_WORKER:
                return None
            state['n'] += 1
            for old in _ex_os.listdir(tmp):
                _ex_os.remove(_ex_os.path.join(tmp, old))
            r = _dd_call('GET', '%s/api/v2/rum/replay/sessions/%s/views/%s/segments' % (DD_API, v['s'], v['v']), 'recording', headers={'Authorization': 'Bearer %s' % _dd_tok, 'Accept-Encoding': 'deflate'})
            if r.status_code != 200:
                return (None, 'HTTP %d' % r.status_code)
            if len(r.content) > EX_MAX_BYTES:
                return (None, 'too large')
            if not r.content.strip():
                return (None, 'empty')
            p = _ex_os.path.join(tmp, '%s.json' % v['v'])
            with open(p, 'wb') as fh:
                fh.write(r.content)
            return (p, None)
        def prio(r):            # the page opened latest against the billed window first: the cheapest and strongest cases
            vs = by_task.get(str(r['T']).lower()) or []
            bs = max(_ex_ts(r['WS']), _ex_ts(r['WE']) - float(r['M']) * 60)
            return -(vs[0]['at'] - bs) if vs else 0
        for r in sorted(todo, key=prio):
            ws, we = _ex_ts(r['WS']), _ex_ts(r['WE'])
            u = {'rd': rd, 'bs': max(ws, we - float(r['M']) * 60), 'we': we, 'links_clicked': meta.get(str(r['R'])), 'first_event': ev.get(str(r['R'])), 'needles': _ex_needles(data.get(str(r['T']).lower()), ptxt.get(par.get(str(r['T']).lower()) or ''))}
            views = by_task.get(str(r['T']).lower()) or []
            g0 = {'coverage': coverage is not None and coverage >= EX_COVERAGE_MIN, 'availability': der.get(str(r['P'])) == 0, 'familiarity': 'reviewer'}
            if str(r['P']) not in der_seen:
                res = None                          # the gated-input step has not reached this project yet: left for a later run
            elif str(r['P']) not in der:
                res = {'status': 'unresolved', 'reason': 'the project template is not readable', 'guards': g0, 'views_read': 0}
            elif not u['needles']:
                res = {'status': 'no_material', 'reason': 'no text to look for in the task data or the response under review: not a material-bearing task for this test', 'guards': g0, 'views_read': 0}
            else:
                try:
                    res = _ex_judge(u, views, fetch, g0)
                except _DDAuth:
                    raise
                except Exception as e:
                    res = {'status': 'unresolved', 'reason': 'error: ' + _dd_mask(repr(e))[:200], 'guards': g0, 'views_read': 0}
            if res is None:
                rep['left'] += 1
                continue
            vv = res.get('view') or (views[0] if views else {})
            rows.append({'r': str(r['R']), 't': str(r['T']), 'p': str(r['P']), 'pn': None if r['PN'] is None or r['PN'] != r['PN'] else str(r['PN']), 'm': round(float(r['M']), 1), 'bs': _ex_iso(u['bs']), 'we': _ex_iso(we),
                         'fv': _ex_iso(views[0]['at']) if views else None, 'ex': _ex_iso(res.get('exposed_at')), 'mb': res.get('minutes_before'), 'st': res['status'], 'why': res.get('reason') or '',
                         'how': res.get('how'), 'hc': _EX_HOW_CODE.get(res.get('how')), 'g': _ex_json.dumps(res.get('guards') or {}), 'v': vv.get('v'), 's': vv.get('s'), 'vn': len(views), 'vr': res.get('views_read') or 0})
            rep['judged'] += 1
            rep['findings'] += 1 if res['status'] == 'finding' else 0
        for old in _ex_os.listdir(tmp):
            _ex_os.remove(_ex_os.path.join(tmp, old))
    if rows:
        _dd_insert('DD_EXPOSURE', 'EUID, ANALYSIS_RUN_ID, TASK_RESPONSE_ID, TASK_ID, PROJECT_ID, PROJECT_NAME, MINUTES, BILLED_START, WINDOW_END, FIRST_VIEW_AT, EXPOSED_AT, MINUTES_BEFORE, STATUS, REASON, HOW, HOW_CODE, GUARDS, VIEW_ID, SESSION_ID, VIEWS_N, VIEWS_READ, RUN_ID, AT',
                   "%s, %s, f.value:r::string, f.value:t::string, f.value:p::string, f.value:pn::string, f.value:m::float, TRY_TO_TIMESTAMP_NTZ(f.value:bs::string), TRY_TO_TIMESTAMP_NTZ(f.value:we::string), TRY_TO_TIMESTAMP_NTZ(f.value:fv::string), "
                   "TRY_TO_TIMESTAMP_NTZ(f.value:ex::string), f.value:mb::float, f.value:st::string, f.value:why::string, f.value:how::string, f.value:hc::string, f.value:g::string, f.value:v::string, f.value:s::string, f.value:vn::number, f.value:vr::number, %s, SYSDATE()"
                   % (wi_sqlstr(eu), wi_sqlstr(key), wi_sqlstr(RUN_ID)), rows, chunk=100)
    q("DELETE FROM %s.DD_EXPOSURE_WORKER WHERE EUID = %s" % (S, wi_sqlstr(eu)))
    q("INSERT INTO %s.DD_EXPOSURE_WORKER (EUID, ANALYSIS_RUN_ID, COMPLETE, COVERAGE, UNITS, JUDGED, NOTE, RUN_ID, AT) SELECT %s, %s, %s, %s, %d, %d, %s, %s, SYSDATE()" % (
        S, wi_sqlstr(eu), wi_sqlstr(key), 'TRUE' if rep['left'] == 0 else 'FALSE', 'NULL' if coverage is None else repr(round(coverage, 3)), len(units), len(done) + rep['judged'],
        wi_sqlstr('%d tasks left for a later run' % rep['left'] if rep['left'] else ''), wi_sqlstr(RUN_ID)))
    return rep

try:
    _wi_raw.query("CREATE TABLE IF NOT EXISTS %s.DD_EXPOSURE (EUID STRING, ANALYSIS_RUN_ID STRING, TASK_RESPONSE_ID STRING, TASK_ID STRING, PROJECT_ID STRING, PROJECT_NAME STRING, MINUTES FLOAT, BILLED_START TIMESTAMP_NTZ, WINDOW_END TIMESTAMP_NTZ, "
                  "FIRST_VIEW_AT TIMESTAMP_NTZ, EXPOSED_AT TIMESTAMP_NTZ, MINUTES_BEFORE FLOAT, STATUS STRING, REASON STRING, HOW STRING, GUARDS STRING, VIEW_ID STRING, SESSION_ID STRING, VIEWS_N NUMBER, VIEWS_READ NUMBER, RUN_ID STRING, AT TIMESTAMP_NTZ)" % WI_SCHEMA)
    if not len(_wi_raw.query("SELECT 1 FROM HEX_DATA.INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = '__WORKER_INVESTIGATION' AND TABLE_NAME = 'DD_EXPOSURE' AND COLUMN_NAME = 'HOW_CODE'")):
        _wi_raw.query("ALTER TABLE %s.DD_EXPOSURE ADD COLUMN HOW_CODE STRING" % WI_SCHEMA)      # wording step 3 (Hex's SQL parser rejects ADD COLUMN IF NOT EXISTS)
    _wi_raw.query("CREATE TABLE IF NOT EXISTS %s.DD_EXPOSURE_WORKER (EUID STRING, ANALYSIS_RUN_ID STRING, COMPLETE BOOLEAN, COVERAGE FLOAT, UNITS NUMBER, JUDGED NUMBER, NOTE STRING, RUN_ID STRING, AT TIMESTAMP_NTZ)" % WI_SCHEMA)
    _ex_tok = globals().get('_dd_tok')
    if not EX_ENABLED:
        _ex_log.append({'skipped': 'EX_ENABLED is False'})
    elif not _ex_tok or globals().get('wi_dd_segtools') is None:
        _ex_log.append({'skipped': 'no Datadog token or replay tools'})
    else:
        _ex_dir = _ex_os.path.dirname(wi_dd_segtools.__file__)
        with open(_ex_os.path.join(_ex_dir, 'readability.py'), 'wb') as _ex_fh:
            _ex_fh.write(_ex_zlib.decompress(_ex_b64.b64decode(''.join(_EX_FILE.split()))))
        _ex_sys.modules.pop('readability', None)
        wi_dd_readability = _ex_importlib.import_module('readability')
        _ex_orig_load, _ex_cache = wi_dd_readability.load_events, {'p': None, 'e': None}
        def _ex_load(path):            # a recording is decoded once, not once per piece of material text
            if _ex_cache['p'] != path:
                _ex_cache['e'] = None
                _ex_cache['e'] = _ex_orig_load(path)
                _ex_cache['p'] = path
            return _ex_cache['e']
        wi_dd_readability.load_events = _ex_load
        # workers whose latest analysis has Datadog rows and no complete exposure pass for it; the Datadog key carries the analysis run
        _ex_w = _wi_raw.query("SELECT w.EUID AS E, COALESCE(w.LAST_RUN_ID, '') || '|' || %s AS K FROM %s.WORKERS_ANALYSED w JOIN %s.DD_WORKER d ON d.EUID = w.EUID AND d.STATUS = 'ok' "
                              "LEFT JOIN %s.DD_EXPOSURE_WORKER x ON x.EUID = w.EUID AND x.ANALYSIS_RUN_ID = COALESCE(w.LAST_RUN_ID, '') || '|' || %s AND x.COMPLETE "
                              "WHERE x.EUID IS NULL AND (w.EUID IN (%s) OR (%s AND w.LAST_RUN_AT < DATEADD('minute', -%d, SYSDATE()))) ORDER BY w.LAST_RUN_AT DESC LIMIT %d"      # this run's workers, and (not in a run the app started) workers no other run is still working on
                              % (wi_sqlstr(EX_VERSION), WI_SCHEMA, WI_SCHEMA, WI_SCHEMA, wi_sqlstr(EX_VERSION), WI_EU_LIST, 'FALSE' if WI_DISPATCHED else 'TRUE', DD_BACKFILL_MIN_AGE_MINUTES, EX_WORKERS_PER_RUN))
        for _, _ex_r in _ex_w.iterrows():
            if _ex_left() <= 0:
                _ex_log.append({'stopped': 'time budget'})
                break
            try:
                _wi_raw.query("DELETE FROM %s.DD_EXPOSURE WHERE EUID = %s AND ANALYSIS_RUN_ID <> %s" % (WI_SCHEMA, wi_sqlstr(str(_ex_r['E'])), wi_sqlstr(str(_ex_r['K']))))
                _ex_log.append(_ex_worker(wi_dd_readability, str(_ex_r['E']), str(_ex_r['K'])))
            except _DDAuth as _ex_e:
                _ex_log.append({'stopped': 'Datadog refused the token: %s' % str(_ex_e)[:200]})
                break
            except Exception as _ex_e:
                _ex_log.append({'euid': _ex_r['E'], 'error': _dd_mask(repr(_ex_e))[:300]})
        _ex_cache['e'] = None
except Exception as _ex_e2:
    _ex_log.append({'error': str(globals().get('_dd_mask', str)(repr(_ex_e2)))[:300]})
try:
    _wi_raw.query("INSERT INTO %s.DD_RUN_LOG SELECT %s, SYSDATE(), %s, %s" % (WI_SCHEMA, wi_sqlstr(RUN_ID + '|exposure'), repr(round(_ex_time.time() - _ex_t0, 1)), wi_sqlstr(str(globals().get('_dd_mask', str)(_ex_json.dumps(_ex_log))))))
except Exception as _ex_e3:
    print('exposure log not written')
print('exposure: %d workers, %.0f s' % (len([x for x in _ex_log if 'units' in x]), _ex_time.time() - _ex_t0))
wi_done_exposure = RUN_ID
