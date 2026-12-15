# Cell 44: Cards: evidence summary
# type CODE, cellId fec8f584-2b69-5de6-931d-e9ae8d9ecb7e

# Cards, part 5: the evidence summary (Ruben, 2026-12-10), collapsed, with its "Copy as" buttons. Copied from the one-worker app's cell "Evidence summary".
# Change it in the one-worker app; do not edit here. The list cell gives each worker's copy its own element ids.
# Linked accounts and referrals are not loaded in this app, so the summary has no line for them.
import re
import json
import pandas as pd
from html import escape

def sw_evidence_summary(wi_verdict_evidence, wi_verdict_scope, ai_scores, project_scores, paste_signals, untrusted_input, platform_flags, ai_agent_inputs, suspicious_teams, linked_accounts, referrals, admin_actions, worker_profile, earnings_summary, wi_evidence_owners, wi_dd_worker, wi_dd_replay):
    """Evidence summary of one worker, collapsed; '' when there is no red flag to list."""
    _ES_MAX_LINKS = WIS_EVIDENCE_MAX_LINKS      # example links per line
    _ES_MAX_NAMES = WIS_EVIDENCE_MAX_NAMES      # project or team names spelled out per line

    def _es_df(x):
        return x if x is not None else pd.DataFrame()

    def _es_num(df, col):
        if df is None or len(df) == 0 or col not in df.columns:
            return None
        x = df.iloc[0][col]
        return None if pd.isna(x) else float(x)

    def _es_short(name, n=48):
        """Long names keep their start and their end: projects often share a long opening and differ only in the last words."""
        name = re.sub(r'\s+', ' ', str(name or '')).strip()
        if len(name) <= n:
            return name
        head, tail = name[:n - 17], name[-16:]
        head = head[:head.rfind(' ')] if ' ' in head[12:] else head          # cut at word ends where there is one
        tail = tail[tail.find(' ') + 1:] if ' ' in tail[:-4] else tail
        return head.rstrip(' -:,') + ' … ' + tail

    def _es_names(counts):
        """counts: list of (name, count text), largest first. Spells out the first few; returns them joined and the number of names left out."""
        shown = ['%s (%s)' % (_es_short(k), v) for k, v in counts[:_ES_MAX_NAMES]]
        return ', '.join(shown), len(counts) - len(shown)

    def _es_where(df, more=False):
        """Where the responses are: "on T tasks in P projects: name (n), name (n) and K more". more: the tasks are counted as "T more tasks" (after a first one spelled out)."""
        by = df.groupby('project_name').size().sort_values(ascending=False)
        t, p = int(df['task_id'].nunique()), len(by)
        if p <= 1:
            return wi_t('summary.where', more=more, t=t, p=p, project=_es_short(by.index[0]) if p else None)
        names, rest = _es_names([(k, format(int(v), ',')) for k, v in by.items()])
        return wi_t('summary.where', more=more, t=t, p=p, names=names, rest=rest)

    def _es_order(df):
        """Strongest first, as on the verdict card: the larger the pasted share of the field, then the larger weight."""
        tl, fl = pd.to_numeric(df['text_length'], errors='coerce'), pd.to_numeric(df['field_length'], errors='coerce')
        return df.assign(_len=pd.to_numeric(df['weight'], errors='coerce').fillna(0),
                         _share=(tl / fl.where(fl > 0)).clip(upper=1).round(1).fillna(-1)).sort_values(['tier', '_share', '_len'], ascending=[True, False, False])

    def _es_links(df):
        """Up to _ES_MAX_LINKS review links, one per task first, no response twice."""
        df = _es_order(df[df['review_link'].notna()]) if len(df) else df
        if not len(df):
            return []
        df = df.drop_duplicates('task_response_id')
        first = df.drop_duplicates('task_id')
        picked = pd.concat([first, df[~df.index.isin(first.index)]]).head(_ES_MAX_LINKS)
        return [str(u) for u in picked['review_link']]

    # Evidence type (tier label, or its start) -> the whole line, from the count n and where the responses are. Only labels of the "ai_use" category reach this list:
    # the time and poor-work evidence has its own one-line sections below.
    _ES_UNIT = {
        'Pasted from ': lambda lab, n, where: wi_t('summary.ai.pasted_from', n=n, source=lab[len('Pasted from '):], where=where),
        "Pasted with an AI assistant's copy button": lambda lab, n, where: wi_t('summary.ai.copy_button', n=n, where=where),
        'AI artifact left in the work': lambda lab, n, where: wi_t('summary.ai.artifact', n=n, where=where),
        'Platform flag: automated typing detected': lambda lab, n, where: wi_t('summary.ai.autotyper', n=n, where=where),
    }

    # The same lines by the label's catalog key, where the pipeline named one (wording step 3); a, the row's values (text_args).
    _ES_UNIT_KEY = {
        'evidence.paste_mark.label.named': lambda a, n, where: wi_t('summary.ai.pasted_from', n=n, source=a.get('platform'), where=where),
        'evidence.paste_mark.label.unnamed': lambda a, n, where: wi_t('summary.ai.copy_button', n=n, where=where),
        'evidence.artifact.label': lambda a, n, where: wi_t('summary.ai.artifact', n=n, where=where),
        'evidence.autotyper_flag.label': lambda a, n, where: wi_t('summary.ai.autotyper', n=n, where=where),
    }

    def _es_key(r, col='label_key'):
        k = r.get(col) if hasattr(r, 'get') else None
        return k if isinstance(k, str) and k else None

    def _es_sentence(lab, n, where, r=None):
        k = _es_key(r) if r is not None else None
        if k:
            f = _ES_UNIT_KEY.get(k)
            return f(_wi_args(r.get('text_args')), n, where) if f else wi_t('summary.ai.other', label=lab, n=n, where=where)
        for k, f in _ES_UNIT.items():
            if lab.startswith(k):
                return f(lab, n, where)
        return wi_t('summary.ai.other', label=lab, n=n, where=where)

    def _es_group_lines(rows):
        """One line per evidence type (tier label), strongest tier first, then the most frequent."""
        out = []
        if not len(rows):
            return out
        g = rows.groupby(['tier', 'tier_label']).size().reset_index(name='n').sort_values(['tier', 'n'], ascending=[True, False])
        for _, x in g.iterrows():
            df = rows[(rows['tier'] == x['tier']) & (rows['tier_label'] == x['tier_label'])]
            lab, kind = str(x['tier_label']), str(df['kind'].iloc[0])
            if kind == 'copy_then_paste':
                out.extend(_es_copy_paste(df))
                continue
            out.append((_es_sentence(lab, len(df), _es_where(df), df.iloc[0]), _es_links(df)))
        return out

    def _es_copy_paste(df):
        """The fastest copy-then-paste spelled out with its numbers, then a count of the rest."""
        secs = pd.to_numeric(df['detail'].astype(str).str.extract(r'(\d+)\s*s')[0], errors='coerce')
        if 'text_key' in df.columns:      # the seconds the pipeline wrote into DETAIL, from its values where it named a key (wording step 3)
            secs = pd.Series([_wi_args(a).get('gap_s', x) if _es_key(r, 'text_key') else x for (_, r), a, x in zip(df.iterrows(), df['text_args'], secs)], index=df.index)
            secs = pd.to_numeric(secs, errors='coerce')
        df = df.assign(_rate=(pd.to_numeric(df['text_length'], errors='coerce') / secs.where(secs > 0)).fillna(0)).sort_values('_rate', ascending=False)
        top = df.iloc[0]
        if _es_key(top, 'text_key') == 'evidence.copy_then_paste.why':      # the first sentence of the view's "why", as its own whole line (wording step 3)
            _a = _wi_args(top.get('text_args'))
            if 'field_key' in _a:      # no field label: the line names no field (the card says "a field")
                _a = {k: v for k, v in _a.items() if k not in ('field', 'field_key')}
            _t = wi_tk('summary.ai.copy_paste_top', _a, project=_es_short(top['project_name']))
            if _t is not None:
                out = [(_t, [str(top['review_link'])] if pd.notna(top['review_link']) else [])]
                rest = df[df['task_response_id'] != top['task_response_id']]
                if len(rest):
                    out.append((wi_t('summary.ai.copy_paste_rest', where=_es_where(rest, more=True)), _es_links(rest)))
                return out
        first = str(top['why'] or '').split('. ')[0].rstrip('.')
        first = re.sub(r'^The worker copied', 'copied', first).replace(' into "a field"', '')
        out = []
        if first.startswith('copied'):
            out.append((wi_t('summary.ai.copy_paste_top', project=_es_short(top['project_name']), what=first), [str(top['review_link'])] if pd.notna(top['review_link']) else []))
            rest = df[df['task_response_id'] != top['task_response_id']]
            if len(rest):
                out.append((wi_t('summary.ai.copy_paste_rest', where=_es_where(rest, more=True)), _es_links(rest)))
        else:
            out.append((wi_t('summary.ai.copy_paste_all', where=_es_where(df)), _es_links(df)))
        return out

    def _es_date(ts):
        return pd.to_datetime(ts).strftime('%b %-d, %Y')

    _es_ev = wi_ev_shown(_es_df(wi_verdict_evidence))      # tier_label, why and quote from the catalog where the pipeline named a key (wording step 3)
    _es_sc = wi_verdict_scope.iloc[0] if wi_verdict_scope is not None and len(wi_verdict_scope) else None
    _es_analyzed = _es_sc is not None and pd.notna(_es_sc['tasks']) and int(_es_sc['tasks']) > 0
    _es_hits = _es_ev[_es_ev['tier'] <= 2] if len(_es_ev) else _es_ev

    def _es_cat(cat):
        return _es_hits[_es_hits['category'] == cat] if len(_es_hits) else _es_hits

    # 1. Disallowed AI use: evidence hits, then the detector, then the paste-signal and untrusted-input rates, then the platform's all-time autotyper count
    _es_ai = _es_group_lines(_es_cat('ai_use'))      # (text, [links])
    _es_z, _es_nresp, _es_cnt, _es_n3 = _es_num(ai_scores, 'z_avg'), _es_num(ai_scores, 'n_responses'), _es_num(ai_scores, 'n'), _es_num(ai_scores, 'n_3')
    _es_share3 = (_es_n3 / _es_cnt) if _es_cnt and _es_n3 is not None else None
    _es_ps = _es_df(project_scores)
    _es_ps_hit = _es_ps[(_es_ps['scored'] >= WIS_Z_PROJECT_MIN_SCORED) & (_es_ps['flagged'] / _es_ps['scored'] >= WIS_SHARE_RED)] if len(_es_ps) else _es_ps
    if (_es_z is not None and _es_z > WIS_Z_RED) or (_es_share3 is not None and _es_share3 >= WIS_SHARE_RED) or len(_es_ps_hit):
        _es_pct3 = round(100 * _es_share3) if _es_share3 is not None else None
        _es_t = wi_t('summary.ai.detector', has_z=_es_z is not None, z=_es_z, n=int(_es_nresp or _es_cnt or 0), above3=_es_pct3 is not None, pct=_es_pct3)
        if len(_es_ps_hit):      # a second sentence
            _es_psh = _es_ps_hit.assign(_s=_es_ps_hit['flagged'] / _es_ps_hit['scored']).sort_values(['_s', 'scored'], ascending=[False, False])
            _es_psn, _es_psr = _es_names([(r['project_name'] or r['project_id'], wi_t('summary.ai.n_of_m', flagged=int(r['flagged']), scored=int(r['scored']))) for _, r in _es_psh.iterrows()])
            _es_t += ' ' + wi_t('summary.ai.projects_flagged', p=len(_es_psh), names=_es_psn, rest=_es_psr)
        _es_ai.append((_es_t, []))
    _es_rp, _es_rpn, _es_rpa = wi_paste_share(paste_signals, wi_verdict_evidence, wi_verdict_scope)      # the paste hits of the analysis once the worker is analyzed
    if _es_rp is not None and _es_rp >= WIS_SHARE_RED:
        _es_ai.append((wi_t('summary.ai.paste_hits' if _es_rpa else 'summary.ai.paste_signals', pct=round(100 * _es_rp), n=int(_es_rpn or 0)), []))
    _es_ru = _es_num(untrusted_input, 'untrusted_ratio')
    if _es_ru is not None and _es_ru >= WIS_SHARE_RED:
        _es_ai.append((wi_t('summary.ai.untrusted', pct=round(100 * _es_ru)), []))
    _es_auto = _es_num(platform_flags, 'autotyper_n')
    if _es_auto and not (len(_es_hits) and (_es_hits['kind'] == 'autotyper_flag').any()):
        _es_ai.append((wi_t('summary.ai.autotyper', n=int(_es_auto)), []))      # no {where}: "(all time)"
    # An AI agent that drove inputs (cell "AI agent inputs", all time). Presence alone is left out: the platform's flag fires on it whatever the agent did.
    _es_ag = _es_df(ai_agent_inputs)
    _es_agn, _es_age = _es_num(_es_ag, 'driven_n') or 0, _es_num(_es_ag, 'driven_events') or 0
    if _es_agn:
        _es_agl = []
        try:
            import json as _es_json
            _es_agl = ['https://app.surgehq.ai/projects/%s/review_task_response?task_response_id=%s' % (x['p'], x['r']) for x in (_es_json.loads(_es_ag.iloc[0]['driven_top']) or []) if x and x.get('p') and x.get('r')][:_ES_MAX_LINKS]
        except Exception:
            _es_agl = []
        _es_ai.append((wi_t('summary.ai.agent', inputs=int(_es_age), n=int(_es_agn)), _es_agl))

    # Session recordings (Datadog, cells "Datadog: worker" and "Datadog: recordings read"): the strongest replay-test results only (even typing speed across character classes,
    # machine-speed keystrokes, clicks dispatched by a program). The other results stay on the "Session recordings" card.
    try:
        import json as _es_ddj
        _es_ddw, _es_ddr = _es_df(wi_dd_worker), _es_df(wi_dd_replay)
        for _es_ddf in (_es_ddj.loads(_es_ddw.iloc[0]['flags']) if len(_es_ddw) and isinstance(_es_ddw.iloc[0]['flags'], str) else []):
            _es_ddc = {'flat_some': 'flat'}.get(_es_ddf.get('code'), _es_ddf.get('code'))
            if _es_ddc not in ('flat', 'machine_keys', 'agent_driving', 'unexplained'):
                continue
            _es_ddl = []      # recordings that carry the same flag; each link opens at the flag's moment when the pipeline stored one
            for _, r in _es_ddr.iterrows():
                _es_ddm = [x for x in (_es_ddj.loads(r['flags']) if isinstance(r.get('flags'), str) else []) if x.get('code') == _es_ddc]
                if _es_ddm:
                    _es_ddl.append('https://app.datadoghq.com/rum/replay/sessions/%s?seed=%s' % (r['session_id'], r['view_id']) + (('&from=%d' % int(_es_ddm[0]['ts'])) if _es_ddm[0].get('ts') else ''))
            _es_ddl = _es_ddl[:_ES_MAX_LINKS]
            _es_ddt = str(_es_ddf.get('text') or '')
            _es_ddk = wi_tk(_es_ddf.get('key'), _es_ddf.get('args')) if _es_ddf.get('key') else None      # the flag's sentence from the catalog (wording step 3), without its period
            if _es_ddk is not None:
                _es_ddt = _es_ddk[:-1] if _es_ddk.endswith('.') else _es_ddk
            _es_ddh, _es_dds, _es_ddx = _es_ddt.partition(' (')      # the flag's text from the pipeline: its head in bold, the parenthesis after it as it is
            _es_ai.append((wi_t('summary.ai.recordings', head=_es_ddh, detail=_es_dds + _es_ddx), _es_ddl))
    except Exception:
        pass

    # 2. Time inflation: one line
    _es_tr, _es_tp = _es_cat('time_inflation'), []
    if len(_es_tr):
        _es_lab = _es_tr['tier_label'].astype(str)
        # which time-report label: by its catalog key where the pipeline named one (wording step 3), else by the label's text
        _es_lk = _es_tr['label_key'] if 'label_key' in _es_tr.columns else pd.Series([None] * len(_es_tr), index=_es_tr.index)
        _es_kd = _es_lk.map(lambda k: isinstance(k, str) and k != '')
        def _es_lab_is(keys, prefix):
            return _es_lk.isin(keys).where(_es_kd, _es_lab.str.startswith(prefix)).astype(bool)
        _es_mb = pd.Series([bool(_wi_args(a).get('maybe')) for a in _es_tr['text_args']], index=_es_tr.index) if 'text_args' in _es_tr.columns else pd.Series(False, index=_es_tr.index)
        _es_long = _es_tr[_es_lab_is(['evidence.time_report.label.longer'], 'Time report longer')]
        _es_maybe = int((_es_lab_is(['evidence.time_report.label.longer'], 'Time report longer') & _es_mb).where(_es_kd, _es_lab.str.startswith('Time report longer than the tasks it covers (')).astype(bool).sum())      # keyed: the label's maybe value
        if len(_es_long):
            _es_over = pd.to_numeric(_es_long['weight'], errors='coerce').max()
            _es_n = len(_es_long)
            _es_tp.append(wi_t('summary.time.longer', n=_es_n, minutes=int(round(_es_over)) if pd.notna(_es_over) and _es_over >= 1 else None, k=_es_maybe))
        _es_extra = int(_es_lab_is(['evidence.time_report.label.topup_full'], 'Extra time report').sum())
        if _es_extra:
            _es_tp.append(wi_t('summary.time.extra', n=_es_extra))
        _es_st = int((_es_tr['kind'] == 'time_stretch').sum())
        if _es_st:
            _es_tp.append(wi_t('summary.time.stretch', n=_es_st))
        _es_exn = int((_es_tr['kind'] == 'time_before_material').sum())
        if _es_exn:
            _es_exm = pd.to_numeric(_es_tr[_es_tr['kind'] == 'time_before_material']['weight'], errors='coerce').sum()
            _es_tp.append(wi_t('summary.time.before_material', n=_es_exn, minutes=int(round(_es_exm))))
        _es_known = _es_lab_is(['evidence.time_report.label.longer', 'evidence.time_report.label.topup_full'],
                               ('Time report longer', 'Extra time report')) | _es_tr['kind'].isin(['time_stretch', 'time_before_material'])
        if (~_es_known).any():
            _es_tp.append(wi_t('summary.time.other', n=int((~_es_known).sum())))
    # (The sleep sentence is in "Claimed time card": it needs the Timeline, which runs last.)

    # 3. Poor work: one line
    _es_pw, _es_pp = _es_cat('poor_work'), []
    if len(_es_pw):
        _es_rej = int((_es_pw['kind'] == 'rejection').sum())
        _es_s0 = int((_es_pw['kind'] == 'review_score_0').sum())
        _es_oth = len(_es_pw) - _es_rej - _es_s0
        if _es_rej:
            _es_pp.append(wi_t('summary.poor.rejected', n=_es_rej))
        if _es_s0:
            _es_pp.append(wi_t('summary.poor.score0', n=_es_s0))
        if _es_oth:
            _es_pp.append(wi_t('summary.poor.other', n=_es_oth))

    # 4. The account: flagged teams, linked accounts, referrer, earlier actions by an admin for an integrity reason (newest first)
    _es_ap = []
    _es_tm = _es_df(suspicious_teams)
    _es_tm = _es_tm[_es_tm['kind'].isin(['confirmed', 'detector_high'])] if len(_es_tm) else _es_tm
    if len(_es_tm):
        _es_tn = [_es_short(n, 60) for n in _es_tm['team_name']]
        _es_ap.append(wi_t('summary.account.teams', n=len(_es_tn), names='; '.join(_es_tn[:_ES_MAX_NAMES]), rest=max(0, len(_es_tn) - _ES_MAX_NAMES)))
    def _es_red(df, direction=None):
        if df is None or not len(df) or 'red_flag' not in df.columns:
            return 0
        if direction is not None:
            df = df[df['direction'] == direction]
        return int(df['red_flag'].astype(bool).sum())
    if _es_red(linked_accounts):
        _es_ap.append(wi_t('summary.account.linked', n=_es_red(linked_accounts)))
    if _es_red(referrals, 'referred_by'):
        _es_ap.append(wi_t('summary.account.referred'))
    _es_aa = _es_df(admin_actions)
    _ES_EARLIER = {'site_block': 'summary.account.earlier.site_block', 'soft_ban': 'summary.account.earlier.soft_ban', 'system_warning': 'summary.account.earlier.system_warning'}      # action_code -> item
    if len(_es_aa):
        _es_aa = _es_aa[(_es_aa['category'] == 'Enforcement') & _es_aa['action_code'].isin(list(_ES_EARLIER)) & _es_aa['admin_reason'].fillna(False).astype(bool)]      # for a reason an admin picked
        if len(_es_aa):
            _es_aa = _es_aa.sort_values('event_at', ascending=False)
            _es_al = ', '.join(wi_t(_ES_EARLIER[r['action_code']], reason=str(r['reason']), date=_es_date(wi_pt(r['event_at']))) for _, r in _es_aa.head(_ES_MAX_NAMES).iterrows())
            _es_ap.append(wi_t('summary.account.earlier', items=_es_al, rest=max(0, len(_es_aa) - _ES_MAX_NAMES)))

    def _es_nob(t):
        return re.sub(r'\*\*(.+?)\*\*', r'\1', t)

    def _es_cap(t):
        return t[:1].upper() + t[1:] if not t.startswith('**') else '**' + t[2:3].upper() + t[3:]

    # Sections: (title or None, one-line text, its links, sub-lines). The AI-use lines are items of their own, first and without a title (Ruben, 2026-12-08: a flat list;
    # the tag on the first line already says "LLM use"). No section has sub-lines now; the renderers still accept them.
    _es_secs = [(None, t, l, []) for t, l in _es_ai]
    if _es_tp:
        _es_secs.append((wi_t('summary.section.time'), _es_cap(_es_nob('; '.join(_es_tp))) + '.', _es_links(_es_tr) if len(_es_tr) else [], []))
    if _es_pp:
        _es_secs.append((wi_t('summary.section.poor'), _es_cap(_es_nob('; '.join(_es_pp))) + '.', _es_links(_es_pw), []))
    if _es_ap:
        _es_secs.append((wi_t('summary.section.account'), _es_cap('; '.join(_es_ap)) + '.', [], []))

    # Header (tag, who, earned and pending), project owners, footer (what was analyzed).
    # The tag and the owners line follow the posting guidelines for #worker-quality-investigations (go/opsbook, "Investigating Workers"):
    # "[worker type - reason - action requested]" as inline code on the first line, then "Name (EUID)" as one link to the profile, and "FYI project owners: @Name, …" at the end. They are in the Summary and Markdown renderings, not in the plain text (profile comment).
    _es_p = _es_df(worker_profile)
    def _es_pv(col):
        if not len(_es_p) or col not in _es_p.columns or pd.isna(_es_p.iloc[0][col]):
            return ''
        return str(_es_p.iloc[0][col]).strip()
    _es_euid = _es_pv('euid')
    _es_name = ('%s %s' % (_es_pv('first_name'), _es_pv('last_name'))).strip()
    _es_type = _es_pv('cohort_group') or _es_pv('cohort') or wi_t('summary.tag.type_unknown')      # worker type = the cohort shown in the header card
    if _es_pv('cohort') and _es_pv('cohort') != _es_type:
        _es_type += ' (%s)' % _es_pv('cohort')
    _es_why = [w for w, on in ((wi_t('summary.tag.llm_use'), bool(_es_ai)), (wi_t('summary.tag.time_inflation'), bool(_es_tp)), (wi_t('summary.tag.low_quality'), bool(_es_pp))) if on][:2]
    # Reasons without "suspected"; the action part is fixed in the tag's text (Ruben, 2026-12-07). The reviewer edits it after pasting if another action is meant.
    _es_tag = wi_t('summary.tag', type=_es_type, reasons=', '.join(_es_why) if _es_why else wi_t('summary.tag.flagged_account'))
    _es_who = ('%s (%s)' % (_es_name, _es_euid)) if _es_name else _es_euid      # one link to the worker's profile
    _es_ow = _es_df(wi_evidence_owners)
    _es_owners = []
    if len(_es_ow):
        for n in _es_ow.sort_values(['ai_hits', 'hits'], ascending=[False, False])['owner_name']:
            if isinstance(n, str) and n.strip() and n.strip() not in _es_owners:
                _es_owners.append(n.strip())
    _es_fyi = wi_t('summary.fyi', n=len(_es_owners[:5]), names=', '.join('@' + n for n in _es_owners[:5])) if _es_owners else ''      # at most 5, AI-use projects first
    _es_url = 'https://app.surgehq.ai/surgers/%s' % _es_euid
    _es_paid, _es_pending = int(round(_es_num(earnings_summary, 'earned_usd') or 0)), int(round(_es_num(earnings_summary, 'pending_usd') or 0))
    def _es_money(who):
        """The line after the tag: who (a link or the EUID, as each rendering needs it), paid and pending."""
        return wi_t('summary.money', who=who, paid=_es_paid, pending=_es_pending)
    if _es_analyzed and pd.notna(_es_sc['window_start']) and pd.notna(_es_sc['window_end']):
        _es_foot = wi_t('summary.footer.window', start=_es_date(_es_sc['window_start']), end=_es_date(_es_sc['window_end']), tasks=int(_es_sc['tasks']), projects=int(_es_sc['projects']))
    else:
        _es_foot = wi_t('summary.footer.not_analyzed')

    def _es_b(t):
        """Text for the screen: escaped, with **…** as bold."""
        return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', escape(t))

    def _es_mdl(links):
        return (' ' + ', '.join('[#%d](%s)' % (i + 1, u) for i, u in enumerate(links))) if links else ''

    def _es_md():
        out = ['`%s`' % _es_tag, _es_money('[%s](%s)' % (_es_who, _es_url))]
        for title, text, links, subs in _es_secs:
            out.append(('- **%s**%s%s' % (title, ' ' + text if text else '', _es_mdl(links))) if title else '- ' + text + _es_mdl(links))
            out.extend('    - ' + t + _es_mdl(l) for t, l in subs)
        return '\n'.join(out + (['', _es_fyi] if _es_fyi else []))      # owners in their own section after an empty line; the review window line is on screen only

    def _es_plain():
        out = [_es_nob(_es_money(_es_euid))]
        for i, (title, text, links, subs) in enumerate(_es_secs):
            if title is None:      # AI-use lines: one group of dashed lines
                out.extend(([''] if i == 0 else []) + ['- ' + _es_nob(text)])
                continue
            out.append('')
            out.append('%s%s' % (title, ' ' + _es_nob(text) if text else ''))
            for t, l in subs:
                out.append('- ' + _es_nob(t))
        return '\n'.join(out)

    def _es_html():
        a = 'color:#60a5fa;text-decoration:none'
        def lk(links):
            return (' ' + ' '.join('<a href="%s" target="_blank" style="%s">#%d</a>' % (escape(u), a, i + 1) for i, u in enumerate(links))) if links else ''
        li = ''.join('<li style="margin:8px 0">%s%s%s%s</li>' % (
            ('<b>%s</b>' % escape(title)) if title else '', (' ' if title else '') + _es_b(text) if text else '', lk(links),
            ('<ul style="margin:4px 0 0 0;padding-left:20px">%s</ul>' % ''.join('<li style="margin:5px 0">%s%s</li>' % (_es_b(t), lk(l)) for t, l in subs)) if subs else '')
            for title, text, links, subs in _es_secs)
        return ('<div style="font-size:14px;line-height:1.5"><code style="font-family:ui-monospace,Menlo,monospace;font-size:12px;background:#111827;border:1px solid #374151;border-radius:4px;padding:2px 6px">%s</code></div>'
                '<div style="font-size:14px;line-height:1.5;margin-top:8px">%s</div><ul style="margin:8px 0;padding-left:20px;font-size:14px;line-height:1.5">%s</ul>'
                '%s<div style="font-size:12px;color:#9ca3af">%s</div>' % (escape(_es_tag), _es_b(_es_money('\x00')).replace('\x00', '<a href="%s" target="_blank" style="%s">%s</a>' % (escape(_es_url), a, escape(_es_who))), li,
                                                                          ('<div style="font-size:14px;margin-bottom:8px">%s</div>' % escape(_es_fyi)) if _es_fyi else '', escape(_es_foot)))

    def _es_rich():
        """The summary as rich text for the clipboard: the same content as the Markdown, as HTML without colors or sizes, so it takes the style of the document it is pasted into."""
        def lk(links):
            return (' ' + ', '.join('<a href="%s">#%d</a>' % (escape(u), i + 1) for i, u in enumerate(links))) if links else ''
        li = ''.join('<li>%s%s%s%s</li>' % (
            ('<b>%s</b>' % escape(title)) if title else '', (' ' if title else '') + _es_b(text) if text else '', lk(links),
            ('<ul>%s</ul>' % ''.join('<li>%s%s</li>' % (_es_b(t), lk(l)) for t, l in subs)) if subs else '')
            for title, text, links, subs in _es_secs)
        return '<p><code>%s</code></p><p>%s</p><ul>%s</ul>%s' % (
            escape(_es_tag), _es_b(_es_money('\x00')).replace('\x00', '<a href="%s">%s</a>' % (escape(_es_url), escape(_es_who))), li, ('<p>%s</p>' % escape(_es_fyi)) if _es_fyi else '')

    def _es_sheet():
        """The AI-use lines only, for one spreadsheet cell (no tag, worker, earnings or other sections): the HTML and its plain text, or two empty texts when there is no
        AI-use line. The HTML is a table of one cell with its lines separated by line breaks, because a spreadsheet gives every paragraph and list item a row of its own.
        The lines start with a bullet character: a cell that starts with a dash can be read as a formula. It is pasted with the cell selected: a paste while typing in a
        cell is always plain text. The cell's style asks for wrapped text, as Google Sheets writes it for a wrapped cell: without it the paste sets the cell to overflow."""
        if not _es_ai:
            return '', ''
        def b(t):
            return re.sub(r'\*\*(.+?)\*\*', r'<span style="font-weight:bold">\1</span>', escape(t))
        def lk(links):
            return (' ' + ', '.join('<a href="%s">#%d</a>' % (escape(u), i + 1) for i, u in enumerate(links))) if links else ''
        return ('<table><tbody><tr><td style="white-space:normal;word-wrap:break-word;wrap-strategy:4">%s</td></tr></tbody></table>' % '<br>'.join('\u2022 ' + b(t) + lk(l) for t, l in _es_ai),
                '\n'.join('\u2022 ' + _es_nob(t) for t, l in _es_ai))

    if _es_secs and _es_euid:
        # "Copy as" buttons need the cell's script to run. Until it does (or if Hex ever stops running scripts in HTML output), the two texts are shown in fold-outs to select by hand.
        _es_pre = 'white-space:pre-wrap;word-break:break-word;font-family:ui-monospace,Menlo,monospace;font-size:12px;line-height:1.5;background:#111827;border:1px solid #374151;border-radius:6px;padding:10px 12px;margin:6px 0 0 0;user-select:all;-webkit-user-select:all'
        _es_btn = 'cursor:pointer;font-size:12px;padding:3px 10px;border:1px solid #4b5563;border-radius:12px;background:#374151;color:#f9fafb;font-family:sans-serif'
        _es_off = 'position:absolute;left:-9999px;top:0;width:10px;height:10px;opacity:0'
        import json as _es_jsm
        _es_js = _es_jsm.dumps      # text inside the script, as a JavaScript string
        _es_sh, _es_shp = _es_sheet()
        return (
            '<details style="background:#1f2937;border:1px solid #374151;border-radius:8px;padding:14px 18px;font-family:sans-serif;color:#f9fafb">'
            '<summary style="cursor:pointer;font-size:14px">%s</summary>'
            '<div style="margin-top:12px">%s</div>'
            '<div id="es-copy" style="display:none;align-items:center;gap:8px;margin-top:12px;font-size:12px;color:#9ca3af"><span>%s</span>'
            '<button type="button" id="es-b-md" style="%s">%s</button><button type="button" id="es-b-rich" style="%s">%s</button>%s<span id="es-msg"></span></div>'
            '<textarea id="es-t-md" readonly style="%s">%s</textarea><textarea id="es-t-rich" readonly style="%s">%s</textarea><textarea id="es-t-sheet" readonly style="%s">%s</textarea><textarea id="es-t-sheet-txt" readonly style="%s">%s</textarea><textarea id="es-t-txt" readonly style="%s">%s</textarea>'
            '<div id="es-fb" style="margin-top:12px;font-size:12px;color:#9ca3af">'
            '<details><summary style="cursor:pointer">%s</summary><pre style="%s">%s</pre></details>'
            '<details style="margin-top:6px"><summary style="cursor:pointer">%s</summary><pre style="%s">%s</pre></details></div>'
            '<script>(function(){'
            'var row=document.getElementById("es-copy"),fb=document.getElementById("es-fb"),msg=document.getElementById("es-msg");'
            'function done(ok,name){msg.textContent=ok?(%s+name):%s;if(!ok){fb.style.display="block";}'
            'if(ok){setTimeout(function(){msg.textContent="";},2500);}}'
            'function copy(id,name){var t=document.getElementById(id),ok=false;'
            'try{t.focus();t.select();ok=document.execCommand("copy");window.getSelection().removeAllRanges();t.blur();}catch(e){ok=false;}'
            'if(!ok&&navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t.value).then(function(){done(true,name);},function(){done(false,name);});return;}'
            'done(ok,name);}'
            # Rich text: the copy puts the HTML on the clipboard (with the plain text beside it, for places that take no formatting).
            'function rich(id,pid,name){var h=document.getElementById(id).value,t=document.getElementById(pid),ok=false,set=false;'
            'function on(e){e.clipboardData.setData("text/html",h);e.clipboardData.setData("text/plain",t.value);e.preventDefault();set=true;}'
            'document.addEventListener("copy",on);'
            'try{t.focus();t.select();ok=document.execCommand("copy")&&set;window.getSelection().removeAllRanges();t.blur();}catch(e){ok=false;}'
            'document.removeEventListener("copy",on);'
            'if(!ok&&navigator.clipboard&&navigator.clipboard.write&&window.ClipboardItem){navigator.clipboard.write([new ClipboardItem({"text/html":new Blob([h],{type:"text/html"}),'
            '"text/plain":new Blob([t.value],{type:"text/plain"})})]).then(function(){done(true,name);},function(){done(false,name);});return;}'
            'done(ok,name);}'
            'document.getElementById("es-b-md").addEventListener("click",function(){copy("es-t-md",%s);});'
            'document.getElementById("es-b-rich").addEventListener("click",function(){rich("es-t-rich","es-t-txt",%s);});'
            'var bs=document.getElementById("es-b-sheet");if(bs){bs.addEventListener("click",function(){rich("es-t-sheet","es-t-sheet-txt",%s);});}'
            'row.style.display="flex";fb.style.display="none";window.__es_ready=true;'
            '})();</script>'
            '</details>' % (wi_t('summary.title'), _es_html(), wi_t('summary.copy.label'), _es_btn, wi_t('summary.copy.markdown'), _es_btn, wi_t('summary.copy.rich'), ('<button type="button" id="es-b-sheet" style="%s">%s</button>' % (_es_btn, wi_t('summary.copy.sheet'))) if _es_sh else '', _es_off, escape(_es_md()), _es_off, escape(_es_rich()), _es_off, escape(_es_sh), _es_off, escape(_es_shp), _es_off, escape(_es_plain()),
                            wi_t('summary.fallback', plain=False), _es_pre, escape(_es_md()), wi_t('summary.fallback', plain=True), _es_pre, escape(_es_plain()),
                            _es_js(wi_t('summary.copy.copied_as')), _es_js(wi_t('summary.copy.failed')), _es_js(wi_t('summary.copy.name_markdown')), _es_js(wi_t('summary.copy.name_rich')), _es_js(wi_t('summary.copy.name_sheet'))))
    else:
        return ''      # always an output: a cell with none shows Hex's "This Python cell has no outputs" box in the app (2026-12-09)
