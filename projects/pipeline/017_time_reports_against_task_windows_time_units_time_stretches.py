# Cell 17: Time reports against task windows: TIME_UNITS, TIME_STRETCHES
# type CODE, cellId f1f6cea3-0eec-4061-bebc-ab0321182fc7

if WI_IDLE:
    print('idle run (no pending request): cell skipped')
else:
    _wi_dep_wi_done_time = wi_done_draft  # runs after the previous step (Hex may otherwise reorder independent cells)
    # TIME INFLATION (stage 10). No inference. Port of the parts of the skill's time reconciliation that carry a finding:
    #   route 1  a time report longer than the task windows it can cover (per report), and "top-up" reports filed on work already fully billed;
    #   route 3  billed hours that MUST fall inside a stretch of 48 hours or more however the reports are placed inside their tasks, against the
    #            two-thirds line (32 of 48).
    # Sources: TIMED_WORK_ENTRIES (reports; filing time and minutes, no work date), TASK_RESPONSES, and the task-response change log
    # (TASK_RESPONSE_VERSIONS) for the first serve of each task, which is the start of the all-attempts task window (created_at is recreated by resets).
    # Not ported: pop-quiz folding, shell / report-as-you-go project shapes (reports on such projects are judged as if standard), the window sanity guard,
    # burst-anchored placement, the per-task reconstruction and the named hold-credit mechanisms (only the mechanical half of the hold check is here).
    import datetime as _tm_dtmod    # not "import datetime": that would shadow the datetime class from Settings, which the ledger helper uses (broke every run with inference on)

    TIME_GATE_H = WIS_TIME_GATE_HOURS     # reporting unlocks for about 24 h after a submission on the same project
    TIME_SCREEN_RATIO, TIME_SCREEN_SLACK_H = WIS_TIME_SCREEN_RATIO, WIS_TIME_SCREEN_SLACK_HOURS     # the skill's screening line: 1.05 x windows + 0.5 h (a label there; here it separates tiers)
    TIME_BATCH_GAP_MIN, TIME_BATCH_MIN, TIME_BATCH_TOL_MIN, TIME_BATCH_TOL_FRAC, TIME_BATCH_MIN_MATCHED = 10, 3, 3.0, 0.10, 0.8
    TIME_STRETCH_LENGTHS_H = tuple(WIS_TIME_STRETCH_HOURS)
    TIME_REPORT_GRACE_DAYS = WIS_TIME_REPORT_GRACE_DAYS   # reports filed up to a week after the window end are read (filing is routinely late)

    WI_SQL_TIME_REPORTS = """
WITH u AS (SELECT ID AS USER_ID, UPPER(EUID) AS EUID FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.USERS WHERE UPPER(EUID) IN (__EUIDS__))
SELECT u.EUID, e.ID AS REPORT_ID, e.PROJECT_ID, p.NAME AS PROJECT_NAME, e.CREATED_AT AS FILED_AT, e.TIME_IN_MINUTES::FLOAT AS MINUTES, e.UPDATED_AT,
  (e.ADMIN_CREATED_BY_USER_ID IS NOT NULL) AS ADMIN_ENTERED, e.TASK_RESPONSE_ID AS FILED_ON_RESPONSE_ID
FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TIMED_WORK_ENTRIES e JOIN u ON u.USER_ID = e.USER_ID
LEFT JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.PROJECTS p ON p.ID = e.PROJECT_ID
WHERE e.DELETED_AT IS NULL AND NOT COALESCE(e._FIVETRAN_DELETED, FALSE) AND COALESCE(e.TIME_IN_MINUTES, 0) > 0
  AND e.CREATED_AT >= DATEADD('day', -__WINDOW_DAYS__, CURRENT_TIMESTAMP()) AND e.CREATED_AT < DATEADD('day', __GRACE__, __END__)
"""
    # One row per task of the worker: a submission (some version delivered or rejected, with a completion time) or a hold (never submitted: in progress, skipped,
    # expired, exited). FIRST_SERVE is the first creation as "in progress" anywhere in the task's version chain; a task with none was born completed (API or synthetic).
    WI_SQL_TIME_TASKS = """
WITH u AS (SELECT ID AS USER_ID, UPPER(EUID) AS EUID FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.USERS WHERE UPPER(EUID) IN (__EUIDS__)),
tr AS (
  SELECT t.ID, t.TASK_ID, t.PROJECT_ID, t.STATUS, t.CREATED_AT, t.COMPLETED_AT, t.UPDATED_AT, u.EUID
  FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASK_RESPONSES t JOIN u ON u.USER_ID = t.USER_ID
  WHERE t.CREATED_AT >= DATEADD('day', -__SCAN_DAYS__, CURRENT_TIMESTAMP()) AND t.COPIED_FROM_ID IS NULL AND NOT COALESCE(t._FIVETRAN_DELETED, FALSE)
),
ev AS (
  SELECT v.ITEM_ID, v.CREATED_AT AS AT, v.EVENT, v.OBJECT_CHANGES:status[1]::int AS STATUS_TO, v.OBJECT_CHANGES:created_at[1]::string AS CREATED_TO
  FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASK_RESPONSE_VERSIONS v JOIN tr ON tr.ID = v.ITEM_ID
  WHERE v.CREATED_AT >= DATEADD('day', -(__SCAN_DAYS__ + 180), CURRENT_TIMESTAMP()) AND (v.EVENT = 'create' OR v.OBJECT_CHANGES:created_at IS NOT NULL)
),
g AS (
  SELECT tr.EUID, tr.TASK_ID, tr.PROJECT_ID, MAX_BY(tr.ID, IFF(tr.STATUS <> 11, 1, 0)) AS TASK_RESPONSE_ID, MIN(tr.CREATED_AT) AS CREATED_AT,
    MIN(tr.COMPLETED_AT) AS SUBMITTED_AT, MAX(tr.UPDATED_AT) AS UPDATED_AT, MAX(tr.STATUS) AS MAX_STATUS, BOOLOR_AGG(tr.STATUS IN (__STATUSES__)) AS HAS_SUBMITTED_STATUS,
    MIN(IFF(e.EVENT = 'create' AND e.STATUS_TO = 1, e.AT, NULL)) AS FIRST_SERVE, COUNT_IF(e.EVENT = 'update' AND e.CREATED_TO IS NOT NULL) AS N_RESETS
  FROM tr LEFT JOIN ev e ON e.ITEM_ID = tr.ID GROUP BY 1, 2, 3
)
SELECT g.EUID, g.TASK_ID, g.PROJECT_ID, g.TASK_RESPONSE_ID, IFF(g.HAS_SUBMITTED_STATUS AND g.SUBMITTED_AT IS NOT NULL, 'submission', 'hold') AS ROW_KIND,
  g.CREATED_AT, g.FIRST_SERVE, COALESCE(g.FIRST_SERVE, g.CREATED_AT) AS WINDOW_START,
  IFF(g.HAS_SUBMITTED_STATUS AND g.SUBMITTED_AT IS NOT NULL, g.SUBMITTED_AT, g.UPDATED_AT) AS WINDOW_END, g.N_RESETS, g.MAX_STATUS,
  (g.FIRST_SERVE IS NULL AND DATEDIFF('second', g.CREATED_AT, COALESCE(g.SUBMITTED_AT, g.UPDATED_AT)) < 60) AS BORN_COMPLETED
FROM g
WHERE COALESCE(IFF(g.HAS_SUBMITTED_STATUS, g.SUBMITTED_AT, NULL), g.UPDATED_AT) >= DATEADD('day', -(__WINDOW_DAYS__ + 3), CURRENT_TIMESTAMP())
"""
    _tm_fill = lambda q: _wi_fill(q).replace('__GRACE__', str(int(TIME_REPORT_GRACE_DAYS)))
    wi_table_rows['TIME_REPORTS'] = wi_refresh('TIME_REPORTS', _tm_fill(WI_SQL_TIME_REPORTS), native_euid=True, filtered=False)
    wi_table_rows['TIME_TASKS'] = wi_refresh('TIME_TASKS', _tm_fill(WI_SQL_TIME_TASKS), native_euid=True, filtered=False)

    def _tm_dt(x):
        """A naive UTC datetime, or None."""
        if x is None or (isinstance(x, float) and pd.isna(x)) or x is pd.NaT:
            return None
        t = pd.Timestamp(x)
        if t is pd.NaT:
            return None
        if t.tzinfo is not None:
            t = t.tz_convert('UTC').tz_localize(None)
        return t.to_pydatetime()

    def _tm_iso(d):
        return None if d is None else d.strftime('%Y-%m-%d %H:%M:%S')

    def _tm_worker(reports, tasks):
        """reports: dicts (id, p, pname, filed, minutes, admin). tasks: dicts (id, rid, p, kind, w0, w1, born). Returns (units, stretches)."""
        subs = [t for t in tasks if t['kind'] == 'submission' and not t['born'] and t['w0'] and t['w1'] and t['w1'] > t['w0']]
        holds = [t for t in tasks if t['kind'] == 'hold' and t['w0'] and t['w1'] and t['w1'] > t['w0']]
        by_id = {t['id']: t for t in subs}
        win_min = lambda t: (t['w1'] - t['w0']).total_seconds() / 60
        comp = sorted(((t, t['w1']) for t in subs), key=lambda x: x[1])
        myrep = sorted((e for e in reports if not e['admin'] and e['filed']), key=lambda e: (e['filed'], str(e['id'])))
        # ---- batch one-to-one pre-pass: a burst of filings whose amounts match distinct task windows one-for-one is per-task filing done late
        attached, batch_assign = set(), {}
        by_pid = {}
        for e in myrep:
            by_pid.setdefault(e['p'], []).append(e)
        for pid, reps in by_pid.items():
            bursts, cur = [], []
            for e in reps:
                if cur and (e['filed'] - cur[-1]['filed']).total_seconds() > TIME_BATCH_GAP_MIN * 60:
                    bursts.append(cur); cur = []
                cur.append(e)
            if cur:
                bursts.append(cur)
            for burst in bursts:
                if len(burst) < TIME_BATCH_MIN:
                    continue
                last = burst[-1]['filed']
                taken = {x[0]['id'] for x in batch_assign.values()}
                cands = [(t, c, win_min(t)) for t, c in comp if t['p'] == pid and t['id'] not in attached and t['id'] not in taken and c <= last]
                if len(cands) < TIME_BATCH_MIN:
                    continue
                pairs = sorted((abs(e['minutes'] - w), str(e['id']), k) for e in burst for k, (t, c, w) in enumerate(cands)
                               if abs(e['minutes'] - w) <= max(TIME_BATCH_TOL_MIN, TIME_BATCH_TOL_FRAC * w))
                used_e, used_k, matched = set(), set(), {}
                for diff, eid, k in pairs:
                    if eid in used_e or k in used_k:
                        continue
                    used_e.add(eid); used_k.add(k); matched[eid] = k
                if len(matched) >= max(TIME_BATCH_MIN, TIME_BATCH_MIN_MATCHED * len(burst)):
                    for eid, k in matched.items():
                        batch_assign[eid] = (cands[k][0], cands[k][1])
        # ---- alignment: each report attaches to the newest not-yet-billed submission of its project inside the 24 h gate before the filing
        chunks = []
        for e in myrep:
            filed, mins = e['filed'], e['minutes']
            same = [(t, c) for t, c in comp if t['p'] == e['p']]
            gate_lo = filed - _tm_dtmod.timedelta(hours=TIME_GATE_H)
            in_gate = [(t, c) for t, c in same if gate_lo <= c <= filed]
            cands = [(t, c) for t, c in in_gate if t['id'] not in attached]
            t = None
            if str(e['id']) in batch_assign:
                t, c = batch_assign[str(e['id'])]
                attached.add(t['id']); gate = 'response'; cands = [(t, c)]; in_gate = [(t, c)]
            elif cands:
                t, c = cands[-1]
                attached.add(t['id']); gate = 'response'
            elif in_gate:
                t, c = in_gate[-1]; gate = 'response (already billed)'
            else:
                c = filed; gate = 'unresolved (no submission on this project in the 24 h before the filing)'
            chunks.append({'e': e, 'end': c, 'filed': filed, 'p': e['p'], 'minutes': mins, 'gate': gate, 'batch': str(e['id']) in batch_assign,
                           'task': t, 'in_gate_ids': [g['id'] for g, _ in in_gate], 'in_gate_min': sum(win_min(g) for g, _ in in_gate),
                           'in_gate_earliest': (min(gc for _, gc in in_gate) if in_gate else None),
                           'plaus_n': len(cands), 'plaus_min': (sum(win_min(g) for g, _ in cands) if cands else None)})
        # ---- route 1 per report: minutes over the summed windows of every submission the report could plausibly cover
        for ch in chunks:
            ch['over'] = bool(ch['gate'] == 'response' and ch['plaus_min'] and ch['minutes'] > ch['plaus_min'])
            ch['excess'] = (ch['minutes'] - ch['plaus_min']) if ch['over'] else None
            ch['above'] = bool(ch['over'] and ch['minutes'] / 60 > ch['plaus_min'] / 60 * TIME_SCREEN_RATIO + TIME_SCREEN_SLACK_H)
            ch['topup'], ch['before_min'], ch['remaining_min'] = None, None, None
        # ---- top-ups: a later report on submissions whose windows earlier reports already billed in full
        by_proj = {}
        for ch in chunks:
            if ch['gate'].startswith('response'):
                by_proj.setdefault(ch['p'], []).append(ch)
        for pid, chs in by_proj.items():
            chs.sort(key=lambda ch: (ch['filed'], str(ch['e']['id'])))
            for i, ch in enumerate(chs):
                covered, ids, earliest = ch['in_gate_min'] or 0.0, set(ch['in_gate_ids']), ch['in_gate_earliest']
                prior = [p for p in chs[:i] if set(p['in_gate_ids']) & ids and (earliest is None or p['filed'] >= earliest)]
                if not prior or covered <= 0:
                    continue
                before = sum(p['minutes'] for p in prior)
                remaining = max(0.0, covered - before)
                ch['before_min'], ch['remaining_min'] = before, remaining
                if before >= covered:
                    ch['topup'] = 'work already fully billed'
                elif ch['minutes'] / 60 > remaining / 60 * TIME_SCREEN_RATIO + TIME_SCREEN_SLACK_H:
                    ch['topup'] = 'over what was left of the window'
        # ---- mechanical half of the hold check: could an unsubmitted attempt on the same project, around the filing, absorb the excess?
        for ch in chunks:
            ch['hold_check'], ch['holds_min'], ch['holds_n'] = None, None, None
            ex = ch['excess'] if ch['over'] else (ch['minutes'] - (ch['remaining_min'] or 0.0) if ch['topup'] else None)
            if ex is None:
                continue
            lo = ch['filed'] - _tm_dtmod.timedelta(minutes=ch['minutes']) - _tm_dtmod.timedelta(hours=24)
            hs = [h for h in holds if h['p'] == ch['p'] and h['w0'] <= ch['filed'] and h['w1'] >= lo]
            hm = sum(win_min(h) for h in hs)
            ch['holds_min'], ch['holds_n'], ch['unit_excess'] = hm, len(hs), ex
            ch['hold_check'] = 'no unsubmitted attempt on this project' if not hs else ('excess exceeds every unsubmitted attempt' if ex > hm else 'an unsubmitted attempt could absorb the excess')
        # ---- route 3: billed minutes that must fall inside a stretch under any placement of each report inside its task window
        def win_for(ch):
            m = _tm_dtmod.timedelta(minutes=ch['minutes'])
            t = ch['task']
            if t is not None:
                w0, w1 = t['w0'], t['w1']
                if (w1 - w0) < m:
                    w0 = w1 - m
                return w0, w1
            return ch['filed'] - _tm_dtmod.timedelta(hours=TIME_GATE_H) - m, ch['filed']
        su = []
        for ch in chunks:
            w0, w1 = win_for(ch)
            su.append((w0, w1, ch['minutes'], ch['end'] - _tm_dtmod.timedelta(minutes=ch['minutes']), ch['end']))
        def ov(a0, a1, b0, b1):
            lo, hi = max(a0, b0), min(a1, b1)
            return max(0.0, (hi - lo).total_seconds() / 60)
        stretches = []
        for L_h in TIME_STRETCH_LENGTHS_H:
            L = _tm_dtmod.timedelta(hours=L_h)
            cand = set()
            for w0, w1, m, s0, s1 in su:
                for x in (w0, w1, s0, s1):
                    cand.add(x); cand.add(x - L)
            scored = []
            for S in cand:
                E = S + L
                floor = sum(max(0.0, m - ((w1 - w0).total_seconds() / 60 - ov(w0, w1, S, E))) for w0, w1, m, s0, s1 in su)
                if floor > 0:
                    scored.append((floor, S, sum(ov(s0, s1, S, E) for w0, w1, m, s0, s1 in su)))
            scored.sort(key=lambda x: (-x[0], x[1]))
            line = L_h * 60 * 2 / 3
            picked = []
            for floor, S, std in scored:      # greedy: the densest stretch, then the densest that does not overlap an earlier pick, while they stay at or over the line
                if picked and floor < line:
                    break
                if all(S >= p[1] + L or S + L <= p[1] for p in picked):
                    picked.append((floor, S, std))
                if len(picked) >= 6:
                    break
            for k, (floor, S, std) in enumerate(picked):
                stretches.append({'len_h': L_h, 'rank': k + 1, 'start': _tm_iso(S), 'end': _tm_iso(S + L), 'floor_h': round(floor / 60, 2), 'end_anchored_h': round(std / 60, 2),
                                  'line_h': round(line / 60, 2), 'qualifies': bool(floor >= line)})
        units = []
        for ch in chunks:
            e, t = ch['e'], ch['task']
            units.append({'rid': str(e['id']), 'p': e['p'], 'pname': e['pname'], 'filed': _tm_iso(ch['filed']), 'minutes': ch['minutes'], 'admin': False, 'gate': ch['gate'], 'batch': ch['batch'],
                          'task_id': t['id'] if t else None, 'resp': t['rid'] if t else None, 'w0': _tm_iso(t['w0']) if t else None, 'w1': _tm_iso(t['w1']) if t else None,
                          'plaus_n': ch['plaus_n'], 'plaus_min': ch['plaus_min'], 'in_gate_n': len(ch['in_gate_ids']), 'in_gate_min': ch['in_gate_min'],
                          'over': ch['over'], 'excess': ch['excess'], 'above': ch['above'], 'topup': ch['topup'], 'before_min': ch['before_min'], 'remaining_min': ch['remaining_min'],
                          'hold_check': ch['hold_check'], 'holds_min': ch['holds_min'], 'holds_n': ch['holds_n']})
        for e in reports:
            if e['admin']:
                units.append({'rid': str(e['id']), 'p': e['p'], 'pname': e['pname'], 'filed': _tm_iso(e['filed']), 'minutes': e['minutes'], 'admin': True, 'gate': 'set aside: entered by an admin',
                              'batch': False, 'over': False, 'above': False})
        return units, stretches

    for _t, _ddl in (('TIME_UNITS', "EUID STRING, REPORT_ID STRING, PROJECT_ID STRING, PROJECT_NAME STRING, FILED_AT TIMESTAMP_NTZ, MINUTES FLOAT, ADMIN_ENTERED BOOLEAN, GATE STRING, BATCH_ONE_TO_ONE BOOLEAN, "
                      "TASK_ID STRING, TASK_RESPONSE_ID STRING, WINDOW_START TIMESTAMP_NTZ, WINDOW_END TIMESTAMP_NTZ, COVERABLE_TASKS NUMBER, COVERABLE_WINDOWS_MIN FLOAT, IN_GATE_TASKS NUMBER, IN_GATE_WINDOWS_MIN FLOAT, "
                      "OVER_WINDOWS BOOLEAN, EXCESS_MIN FLOAT, ABOVE_SCREENING_LINE BOOLEAN, TOPUP_KIND STRING, FILED_BEFORE_MIN FLOAT, REMAINING_WINDOW_MIN FLOAT, HOLD_CHECK STRING, HOLDS_MIN FLOAT, HOLDS_N NUMBER, RUN_ID STRING"),
                     ('TIME_STRETCHES', "EUID STRING, LENGTH_H NUMBER, RANK NUMBER, STRETCH_START TIMESTAMP_NTZ, STRETCH_END TIMESTAMP_NTZ, BILLED_FLOOR_H FLOAT, END_ANCHORED_H FLOAT, LINE_H FLOAT, QUALIFIES BOOLEAN, RUN_ID STRING")):
        wi_dc.query("CREATE TABLE IF NOT EXISTS %s.%s (%s)" % (WI_SCHEMA, _t, _ddl))
        wi_dc.query("DELETE FROM %s.%s WHERE EUID IN (%s)" % (WI_SCHEMA, _t, WI_EU_LIST))
    _tm_rep = wi_dc.query("SELECT EUID, REPORT_ID, PROJECT_ID, PROJECT_NAME, FILED_AT, MINUTES, ADMIN_ENTERED FROM %s.TIME_REPORTS WHERE EUID IN (%s)" % (WI_SCHEMA, WI_EU_LIST))
    _tm_tasks = wi_dc.query("SELECT EUID, TASK_ID, PROJECT_ID, TASK_RESPONSE_ID, ROW_KIND, WINDOW_START, WINDOW_END, BORN_COMPLETED FROM %s.TIME_TASKS WHERE EUID IN (%s)" % (WI_SCHEMA, WI_EU_LIST))
    _tm_rep.columns = [str(c).upper() for c in _tm_rep.columns]
    _tm_tasks.columns = [str(c).upper() for c in _tm_tasks.columns]
    wi_time_run = []
    for _eu in sorted(set(_tm_rep['EUID']) | set(_tm_tasks['EUID'])):
        _reps = [{'id': r['REPORT_ID'], 'p': r['PROJECT_ID'], 'pname': r['PROJECT_NAME'], 'filed': _tm_dt(r['FILED_AT']), 'minutes': float(r['MINUTES']), 'admin': bool(r['ADMIN_ENTERED'])}
                 for r in _tm_rep[_tm_rep['EUID'] == _eu].to_dict('records')]
        _tks = [{'id': r['TASK_ID'], 'rid': r['TASK_RESPONSE_ID'], 'p': r['PROJECT_ID'], 'kind': r['ROW_KIND'], 'w0': _tm_dt(r['WINDOW_START']), 'w1': _tm_dt(r['WINDOW_END']), 'born': bool(r['BORN_COMPLETED'])}
                for r in _tm_tasks[_tm_tasks['EUID'] == _eu].to_dict('records')]
        _units, _stretches = _tm_worker(_reps, _tks)
        wi_insert_json('TIME_UNITS',
            'EUID, REPORT_ID, PROJECT_ID, PROJECT_NAME, FILED_AT, MINUTES, ADMIN_ENTERED, GATE, BATCH_ONE_TO_ONE, TASK_ID, TASK_RESPONSE_ID, WINDOW_START, WINDOW_END, COVERABLE_TASKS, COVERABLE_WINDOWS_MIN, IN_GATE_TASKS, '
            'IN_GATE_WINDOWS_MIN, OVER_WINDOWS, EXCESS_MIN, ABOVE_SCREENING_LINE, TOPUP_KIND, FILED_BEFORE_MIN, REMAINING_WINDOW_MIN, HOLD_CHECK, HOLDS_MIN, HOLDS_N, RUN_ID',
            "%s, f.value:rid::string, f.value:p::string, f.value:pname::string, f.value:filed::timestamp_ntz, f.value:minutes::float, f.value:admin::boolean, f.value:gate::string, f.value:batch::boolean, "
            "f.value:task_id::string, f.value:resp::string, f.value:w0::timestamp_ntz, f.value:w1::timestamp_ntz, f.value:plaus_n::number, f.value:plaus_min::float, f.value:in_gate_n::number, f.value:in_gate_min::float, "
            "f.value:over::boolean, f.value:excess::float, f.value:above::boolean, f.value:topup::string, f.value:before_min::float, f.value:remaining_min::float, f.value:hold_check::string, f.value:holds_min::float, "
            "f.value:holds_n::number, %s" % (wi_sqlstr(_eu), wi_sqlstr(RUN_ID)), _units, chunk=100)
        wi_insert_json('TIME_STRETCHES', 'EUID, LENGTH_H, RANK, STRETCH_START, STRETCH_END, BILLED_FLOOR_H, END_ANCHORED_H, LINE_H, QUALIFIES, RUN_ID',
            "%s, f.value:len_h::number, f.value:rank::number, f.value:start::timestamp_ntz, f.value:end::timestamp_ntz, f.value:floor_h::float, f.value:end_anchored_h::float, f.value:line_h::float, f.value:qualifies::boolean, %s"
            % (wi_sqlstr(_eu), wi_sqlstr(RUN_ID)), _stretches, chunk=100)
        wi_time_run.append({'euid': _eu, 'reports': len(_reps), 'admin_entered': sum(1 for e in _reps if e['admin']), 'submissions': sum(1 for t in _tks if t['kind'] == 'submission'),
                            'born_completed': sum(1 for t in _tks if t['born']), 'holds': sum(1 for t in _tks if t['kind'] == 'hold'),
                            'over_windows': sum(1 for x in _units if x.get('over')), 'over_above_line': sum(1 for x in _units if x.get('above')), 'topups': sum(1 for x in _units if x.get('topup')),
                            'qualifying_stretches': sum(1 for s in _stretches if s['qualifies'])})
    print(wi_time_run)
    wi_mark('Time reports against task windows: TIME_UNITS, TIME_STRETCHES')
    wi_done_time = RUN_ID
