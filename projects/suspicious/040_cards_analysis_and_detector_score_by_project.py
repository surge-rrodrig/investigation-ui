# Cell 40: Cards: analysis and detector score by project
# type CODE, cellId d5043157-12dd-5fe9-8cc4-07ebccbaf0df

# Cards, part 3: the analysis (hits by category) and the detector score by project. Copied from the one-worker app's cells "LLM signals: verdict card" and
# "Detector score by project panel". Change them in the one-worker app; do not edit here.
import json
import re
import pandas as pd
from html import escape

def sw_verdict_card(wi_verdict_evidence, wi_verdict_scope, wi_style, wi_dd_tasks):
    """The analysis of one worker; '' when the worker has not been analyzed."""
    _vc_ev = wi_verdict_evidence if wi_verdict_evidence is not None else pd.DataFrame()
    _vc_ev = wi_ev_shown(_vc_ev)      # tier_label, why and quote from the catalog where the pipeline named a key (wording step 3); else the pipeline's text
    _vc_sc = wi_verdict_scope.iloc[0] if wi_verdict_scope is not None and len(wi_verdict_scope) else None

    def _vc_int(x):
        return 0 if x is None or pd.isna(x) else int(x)

    _VC_BOX = "background:#1f2937;border:1px solid #374151;border-radius:8px;padding:14px 18px;font-family:sans-serif;color:#f9fafb;margin-bottom:12px"
    _VC_SUB = "font-size:12px;color:#9ca3af"
    _VC_TIER = {1: ('#f87171', wi_t('verdict.tier.smoking_gun')), 2: ('#fbbf24', wi_t('verdict.tier.strong_sign')), 3: ('#93c5fd', wi_t('verdict.tier.needs_a_look'))}
    _VC_CATS = [('ai_use', wi_t('verdict.cat.ai_use'), 'tasks_with_text'),
                ('time_inflation', wi_t('verdict.cat.time_inflation'), 'time_reports'),
                ('poor_work', wi_t('verdict.cat.poor_work'), 'tasks_reviewed')]

    _VC_COLLAPSED = ('time_inflation', 'poor_work')     # categories whose card starts collapsed; the headline stays visible

    def _vc_when(x):
        return '' if x is None or pd.isna(x) else wi_t('verdict.when', t=wi_pt(x).strftime('%Y-%m-%d %H:%M'))

    # Ruben's published "Paste log diff viewer" app, opened with its task-response input pre-filled (Hex: ?_<input name>=<JSON-encoded value>). It shows every pasted field of the response.
    _VC_DIFF_URL = 'https://app.hex.tech/15798ba7-5c1f-47af-861c-d2c680eb19a1/app/Paste-log-diff-viewer-WIP-034zAdGM2n2QWzPb4Chx8b/latest?_task_response_input=%%22%s%%22'

    def _vc_has_id(x):
        return x is not None and not (isinstance(x, float) and pd.isna(x)) and str(x) != ''

    _VC_SYNTHETIC_URL = 'https://app.surgehq.ai/projects/b55079b9-66ba-4258-9fc6-5f0adab9dd1b'

    # Datadog recordings (cell "Datadog: page views per task"): the longest view of the task that has a recording.
    _VC_REC = {}
    try:
        for _, _vc_rr in wi_dd_tasks.iterrows():
            if bool(_vc_rr.get('has_replay')) and _vc_has_id(_vc_rr.get('session_id')) and _vc_has_id(_vc_rr.get('view_id')):
                _VC_REC[str(_vc_rr['task_id']).lower()] = ('https://app.datadoghq.com/rum/replay/sessions/%s?seed=%s' % (_vc_rr['session_id'], _vc_rr['view_id']),
                                                           json.loads(_vc_rr['views_json']) if isinstance(_vc_rr.get('views_json'), str) else [])
    except Exception:
        _VC_REC = {}

    def _vc_rec(r):
        u = _VC_REC.get(str(r.get('task_id') or '').lower())
        if not u:
            return ''
        url, at = u[0], None
        try:      # the view that was open at the evidence's time: the link then opens the recording at that moment
            t = int(pd.Timestamp(r['event_at']).timestamp() * 1000)
            for v in u[1]:
                if v.get('a') is not None and v['a'] - 5000 <= t <= v['a'] + float(v.get('d') or 0) * 1000 + 5000:
                    url, at = 'https://app.datadoghq.com/rum/replay/sessions/%s?seed=%s&ts=%d' % (v['s'], v['v'], max(t - 10000, int(v['a']))), t
                    break
        except Exception:
            pass
        return '<a href="%s" target="_blank" style="color:#60a5fa;font-size:13px;margin-left:18px">%s &rarr;</a>' % (escape(url), wi_t('verdict.rec.open', at_point=bool(at)))

    def _vc_chars(r):
        """How much text was pasted, and how much of the submitted field that is. The same wording for every rule that knows the field's length."""
        n, f = r.get('text_length'), r.get('field_length')
        if n is None or pd.isna(n):
            return ''
        n = int(n)
        if f is None or pd.isna(f) or int(f) == 0:
            return wi_t('verdict.chars.pasted', n=n)
        f = int(f)
        if n >= f:      # a paste trimmed afterwards still reads as the whole field (Ruben, 2026-12-08)
            return wi_t('verdict.chars.pasted', n=n, whole=True)
        pct = min(99, round(100 * n / f))
        return wi_t('verdict.chars.pasted', n=n, pct=pct, f=f) if pct >= 1 else wi_t('verdict.chars.pasted', n=n, under_1pct=True, f=f)

    def _vc_key(r, col):
        """The catalog key the pipeline named for a column (label_key, text_key, quote_key), or None."""
        k = r.get(col)
        return k if isinstance(k, str) and k else None

    def _vc_num(v):
        return int(v) if isinstance(v, float) and v.is_integer() else v

    def _vc_timing(r):
        """Timing for the paste rules (the view's DETAIL column): seconds from copying task text to the paste, or fields pasted in a burst."""
        if r.get('kind') not in ('copy_then_paste', 'paste_burst') or not _vc_has(r.get('detail')):
            return ''
        a = _wi_args(r.get('text_args')) if _vc_key(r, 'text_key') or _vc_key(r, 'label_key') else {}
        if r.get('kind') == 'copy_then_paste' and a.get('gap_s') is not None:      # the same values the pipeline wrote into DETAIL
            return escape(wi_t('verdict.timing.copy_then_paste', s=_vc_num(a['gap_s'])))
        if r.get('kind') == 'paste_burst' and a.get('fields_n') is not None and a.get('span_s') is not None:
            return escape(wi_t('verdict.timing.paste_burst', n=_vc_num(a['fields_n']), s=_vc_num(a['span_s'])))
        d = str(r['detail'])      # as the view writes it: "copy to paste: <s> s", "<n> fields in <s> s"
        m = re.fullmatch(r'copy to paste: (\S+) s', d) if r.get('kind') == 'copy_then_paste' else re.fullmatch(r'(\S+) fields in (\S+) s', d)
        if not m:
            return escape(d)
        return escape(wi_t('verdict.timing.copy_then_paste', s=m.group(1)) if r.get('kind') == 'copy_then_paste' else wi_t('verdict.timing.paste_burst', n=m.group(1), s=m.group(2)))

    # One "check first" line per evidence type (the look-alikes the team has seen); shown once per type under a category's summary, not on every line.
    def _vc_hint(r):
        """The evidence type's whole "Check first" line (unescaped), or ''."""
        # Wording from the team logbook's "LLM Look-Alikes" tab (signal numbers in brackets).
        k, lab = r.get('kind'), str(r.get('tier_label') or '')
        if k == 'paste_mark':
            _lk = _vc_key(r, 'label_key')      # a tool named: the "named" label, or the small-part label with its named value
            _named = (_lk == 'evidence.paste_mark.label.named' or (_lk == 'evidence.paste_mark.label.small_part' and bool(_wi_args(r.get('text_args')).get('named')))) if _lk else lab.startswith('Pasted from')
            if not _named:      # the copy-button mark that names no tool [14, 5]
                return wi_t('verdict.hint.translation_mark', label=lab)
            _quote = wi_t('verdict.hint.quote_or_allowed', label=lab)      # [8, 10, 9]
            if 'Google Sans' in str(r.get('detail') or ''):      # [15]
                return wi_t('verdict.hint.google_font', label=lab)
            return _quote
        return {'artifact': wi_t('verdict.hint.artifact', label=lab),      # [8]
                'copy_then_paste': wi_t('verdict.hint.copy_then_paste', label=lab),      # [1, 2]
                'paste_burst': wi_t('verdict.hint.paste_burst', label=lab),      # [2, 16]
                'time_before_material': wi_t('verdict.hint.time_before_material', label=lab), 'ai_agent_flag': wi_t('verdict.hint.ai_agent_flag', label=lab),      # [17]
                'autotyper_flag': wi_t('verdict.hint.autotyper_flag', label=lab)}.get(k, '')      # [29]

    def _vc_hints(df):
        seen, out = set(), []
        for _, r in df.iterrows():
            h, lab = _vc_hint(r), str(r.get('tier_label') or '')
            if h and (lab, h) not in seen:
                seen.add((lab, h))
                out.append('<div style="%s;margin-top:2px">%s</div>' % (_VC_SUB, escape(h)))
        return ''.join(out)

    def _vc_has(x):
        return x is not None and not (isinstance(x, float) and pd.isna(x)) and str(x) != ''

    def _vc_item(r):
        _vc_field = _vc_has(r['field_label'])
        color, name = _VC_TIER.get(int(r['tier']), ('#9ca3af', ''))
        quote = str(r['quote']).strip() if _vc_has(r['quote']) else ''
        if len(quote) > 240:
            quote = quote[:240].rstrip() + '…'
        field = ('<span style="background:#374151;color:#f9fafb;font-weight:700;border-radius:4px;padding:1px 6px;font-family:monospace;font-size:12px">%s</span>' % escape(str(r['field_label']))) if _vc_field else ''
        meta = ' &middot; '.join(x for x in [field, escape(str(r['project_name'])) if _vc_has(r['project_name']) else '', _vc_when(r['event_at']), _vc_chars(r), _vc_timing(r)] if x)
        return ('<div style="border-left:3px solid %s;padding:6px 0 6px 12px;margin:10px 0">'
                '<div%s style="font-size:12px;color:%s;font-weight:700">%s</div>'
                '%s'
                '<div style="%s;line-height:1.7">%s</div>'
                '<div style="margin-top:4px">%s%s%s</div></div>'
                % (color, (' title="%s"' % escape(str(r['why']))) if _vc_has(r.get('why')) else '', color, escape(str(r['tier_label'])), ('<div style="font-size:14px;margin:4px 0;color:#f9fafb">&ldquo;%s&rdquo;</div>' % escape(quote)) if quote else '', _VC_SUB, meta,
                   ('<a href="%s" target="_blank" style="color:#60a5fa;font-size:13px">%s &rarr;</a>' % (
                       escape(str(r['review_link'])), wi_t('verdict.item.open_report' if str(r.get('kind') or '').startswith('time_') else 'verdict.item.open_response', at_field=_vc_field)))
                   if _vc_has(r['review_link']) else '',
                   ('<a href="%s" target="_blank" style="color:#60a5fa;font-size:13px;margin-left:18px">%s &rarr;</a>' % (escape(_VC_DIFF_URL % r['task_response_id']), wi_t('verdict.item.open_diff')))
                   if _vc_field and r.get('kind') in ('paste_mark', 'artifact', 'copy_then_paste') else '', _vc_rec(r)))

    def _vc_top(df, n=3):
        """Returns (shown, rest). Shown: up to n items, strongest tier first, one per task where possible. Within a tier: the larger the share of the submitted field that was pasted, the higher
        (Ruben, 2026-12-03: a small paste with a tool mark is still a hit at its tier, but sits below pastes that make up most of a field); then the longer text (or weight) first."""
        _tl, _fl = pd.to_numeric(df['text_length'], errors='coerce'), pd.to_numeric(df['field_length'], errors='coerce')
        df = df.assign(_len=(df['weight'] if 'weight' in df.columns else df['text_length']).fillna(0),
                       _share=(_tl / _fl.where(_fl > 0)).clip(upper=1).round(1).fillna(-1)).sort_values(['tier', '_share', '_len'], ascending=[True, False, False])
        first = df.drop_duplicates('task_id')
        picked = first.head(n)
        if len(picked) < n:
            picked = pd.concat([picked, df[~df.index.isin(picked.index)].head(n - len(picked))])
        return picked, df[~df.index.isin(picked.index)]

    def _vc_more(rest):
        """Every item the card does not show up front, behind a "Show N more" line, in the same order (Ruben, 2026-12-04: the card replaces the evidence table tab)."""
        if not len(rest):
            return ''
        return ('<details style="margin-top:6px"><summary style="cursor:pointer;%s">%s</summary>%s</details>'
                % (_VC_SUB, wi_t('prior.show_more', n=len(rest)), ''.join(_vc_item(r) for _, r in rest.iterrows())))

    _vc_html = []
    if _vc_sc is None or _vc_int(_vc_sc['tasks']) == 0:
        pass      # the "not analyzed yet" notice is shown by the request card above (cell "LLM signals: request status")
    else:
        _vc_look = []
        for _cat, _title, _den_col in _VC_CATS:
            _rows = _vc_ev[_vc_ev['category'] == _cat] if len(_vc_ev) else _vc_ev
            _hits = _rows[_rows['tier'] <= 2] if len(_rows) else _rows
            _t3 = _rows[_rows['tier'] == 3] if len(_rows) else _rows
            _den = _vc_int(_vc_sc[_den_col])
            if len(_t3):
                _lab = '; '.join('%d &times; %s' % (n, escape(str(l))) for l, n in _t3.groupby('tier_label').size().sort_values(ascending=False).items())
                _t3_top, _t3_rest = _vc_top(_t3, 2)
                _vc_look.append((len(_t3), '<div style="font-size:13px;margin:10px 0 6px 0">%s</div>%s%s%s' % (
                    wi_t('verdict.t3.line', title=_title, n=len(_t3), t=_t3['task_id'].nunique(), labels=_lab),
                    _vc_hints(_t3), ''.join(_vc_item(r) for _, r in _t3_top.iterrows()), _vc_more(_t3_rest))))
            if len(_hits) == 0:
                continue
            _n_tasks = _hits['task_id'].nunique()
            if _cat == 'time_inflation':      # units are time reports and stretches of 48 hours or more
                _n_st = _hits[_hits['kind'] == 'time_stretch']['task_id'].nunique()
                _n_ex = _hits[_hits['kind'] == 'time_before_material']['task_id'].nunique()      # tasks, not reports
                _n_rep = _n_tasks - _n_st - _n_ex
                _parts = ([wi_t('verdict.head.time.reports', n=_n_rep, den=_den)] if _n_rep else []) + \
                         ([wi_t('verdict.head.time.stretches', n=_n_st)] if _n_st else []) + \
                         ([wi_t('verdict.head.time.billed_before', n=_n_ex)] if _n_ex else [])
                _head = wi_t('verdict.head.time', n=max(_n_tasks, 1), items=' and '.join(_parts))      # n: 1 = one instance, 2 or more = a pattern
            elif _cat == 'ai_use':
                _head = wi_t('verdict.head.ai_use', n=max(_n_tasks, 1), den=_den)
            else:
                _head = wi_t('verdict.head.poor_work', n=max(_n_tasks, 1), den=_den)
            _lab = '; '.join('%d &times; %s' % (n, escape(str(l))) for l, n in _hits.groupby('tier_label').size().sort_values(ascending=False).items())
            _top, _rest = _vc_top(_hits, 3)
            # Time inflation and Poor work start collapsed, with the headline as the always-visible summary line (Ruben, 2026-12-03: the focus is AI use). Disallowed AI use stays open.
            _fold = _cat in _VC_COLLAPSED
            _vc_html.append((
                ('<details style="%s;border-color:#f87171"><summary style="cursor:pointer;font-size:18px;font-weight:700"><span style="color:#f87171">%s</span> &mdash; %s</summary>' if _fold else
                 '<div style="%s;border-color:#f87171"><div style="font-size:18px;font-weight:700"><span style="color:#f87171">%s</span> &mdash; %s</div>') +
                '<div style="%s;margin-top:4px">%s</div>%s%s%s' + ('</details>' if _fold else '</div>'))
                % (_VC_BOX, _title, _head, _VC_SUB,
                   wi_t('verdict.card.summary', n=len(_hits), p=_hits['project_id'].nunique(), labels=_lab), _vc_hints(_hits),
                   ''.join(_vc_item(r) for _, r in _top.iterrows()),
                   _vc_more(_rest)))
        # Writing style (cell "Writing style: pasted against typed"): special characters and slips, pasted fields against typed ones. Supports a case; never makes one (team logbook).
        try:
            _vc_st = wi_style.iloc[0] if wi_style is not None and len(wi_style) else None
        except Exception:
            _vc_st = None
        if _vc_st is not None:
            _vc_tn, _vc_pn, _vc_tsp, _vc_psp = (_vc_int(_vc_st[k]) for k in ('typed_n', 'pasted_n', 'typed_special_n', 'pasted_special_n'))
            _vc_tk, _vc_pk = (None if pd.isna(_vc_st[k]) else float(_vc_st[k]) for k in ('typed_slips_per_k', 'pasted_slips_per_k'))
            _vc_sl = []
            _vc_special = False   # the special-characters line was added (it is always the first line)
            if _vc_tn >= 5 and _vc_pn >= 5:
                if _vc_psp / _vc_pn >= 0.5 and _vc_tsp / _vc_tn <= 0.1:
                    _vc_sl.append(wi_t('verdict.style.special', psp=_vc_psp, pn=_vc_pn, tsp=_vc_tsp, tn=_vc_tn))
                    _vc_special = True
                if _vc_tk is not None and _vc_pk is not None and _vc_tk >= 3 and _vc_pk <= _vc_tk / 3:
                    _vc_sl.append(wi_t('verdict.style.slips', tk=_vc_tk, pk=_vc_pk))
            if _vc_sl:
                _vc_sx = []
                try:
                    _vc_sx = [x for x in (json.loads(_vc_st['special_top']) or []) if x and x.get('p') and x.get('r')][:5]
                except Exception:
                    _vc_sx = []
                _vc_look.append((len(_vc_sl), '<div style="font-size:13px;margin:10px 0 6px 0">%s</div>%s'
                                 '<div style="%s;margin-top:2px">%s</div>%s' % (
                    wi_t('verdict.style.head'), ''.join('<div style="border-left:3px solid #93c5fd;padding:4px 0 4px 12px;margin:8px 0;font-size:14px">%s</div>' % x for x in _vc_sl), _VC_SUB, wi_t('verdict.style.check_first'),
                    ('<div style="margin-top:4px;font-size:13px">%s</div>' % wi_t('verdict.style.examples', links=' '.join(
                        '<a href="https://app.surgehq.ai/projects/%s/review_task_response?task_response_id=%s" target="_blank" style="color:#60a5fa;margin-right:10px">#%d</a>' % (x['p'], x['r'], i + 1) for i, x in enumerate(_vc_sx)))) if _vc_sx and _vc_special else '')))
        if _vc_look:
            _vc_html.append('<details style="%s"><summary style="cursor:pointer;font-size:14px">%s</summary>%s</details>'
                            % (_VC_BOX, wi_t('verdict.lower_confidence', n=sum(n for n, _ in _vc_look)), ''.join(h for _, h in _vc_look)))
        _vc_unchecked = []
        try:
            _vc_unchecked = json.loads(_vc_sc['unchecked']) if 'unchecked' in _vc_sc.index and _vc_has(_vc_sc['unchecked']) else []
        except Exception:
            _vc_unchecked = []
        if not _vc_html:      # analyzed, and neither a hit nor a lower-confidence result: say so in one line, so an empty card is not mistaken for a broken one
            _vc_html.append('<div style="%s"><span style="font-size:14px;font-weight:600;color:#facc15">%s</span> <span style="%s">%s</span></div>'      # the answer in yellow so it stands out (Ruben, 2026-12-09); the suggestion stays muted
                            % (_VC_BOX, wi_t('verdict.no_evidence'), _VC_SUB, wi_t('verdict.no_evidence.try')))
        for _note in sorted(set(str(u.get('note') or '') for u in _vc_unchecked)):      # low emphasis: one muted line per reason, so "no evidence" is not read as "checked and clean"
            _us = [u for u in _vc_unchecked if str(u.get('note') or '') == _note]
            _uk, _ua = _us[0].get('k'), _wi_args(_us[0].get('a'))      # the note's catalog key and values (wording step 3): the whole line from the catalog
            if isinstance(_uk, str) and _uk:
                _ut = wi_tk(_uk, _ua, np=len(_us), nr=sum(_vc_int(u.get('n')) for u in _us), plist='\x00', syn='\x01')
                if _ut is not None:
                    _vc_html.append('<div style="font-family:sans-serif;font-size:12px;color:#9ca3af;margin-bottom:6px">%s</div>' % escape(_ut).replace('\x00', '; '.join(escape(str(u.get('p'))) for u in _us)).replace(
                        '\x01', (' <a href="%s" target="_blank" style="color:#60a5fa">%s &rarr;</a>' % (_VC_SYNTHETIC_URL, wi_t('verdict.unchecked.livecompare'))) if _uk == 'scope.unchecked.callback' else ''))
                    continue
            _pre, _why = (_note.split(': ', 1) + [''])[:2]
            _why = ('Their ' + _why[4:]) if _why.lower().startswith('its ') else (_why[:1].upper() + _why[1:])
            # API-submitted (callback) projects such as LiveCompare: the conversations can be read on the synthetic project (team logbook, "Worker investigation tips").
            _syn = (' <a href="%s" target="_blank" style="color:#60a5fa">%s &rarr;</a>' % (_VC_SYNTHETIC_URL, wi_t('verdict.unchecked.livecompare'))) if _pre.startswith('AI use could not be checked') else ''
            _vc_html.append('<div style="font-family:sans-serif;font-size:12px;color:#9ca3af;margin-bottom:6px">%s</div>' % wi_t('verdict.unchecked.line',
                pre=escape(_pre.replace(' on this project', '')), np=len(_us), nr=sum(_vc_int(u.get('n')) for u in _us), plist='; '.join(escape(str(u.get('p'))) for u in _us), why=escape(_why), syn=_syn))
        if 'log_limit_hits' in _vc_sc.index and _vc_int(_vc_sc['log_limit_hits']) > 0:
            _vc_html.append('<div style="font-family:sans-serif;font-size:12px;color:#9ca3af;margin-bottom:6px">%s</div>'
                            % wi_t('verdict.log_limit', n=_vc_int(_vc_sc['log_limit_hits'])))
        # The paste log keeps at most 5,000 characters of a paste: a length at the limit is a lower bound.
        _vc_cap = int(((_vc_ev['kind'].isin(['paste_mark', 'artifact'])) & (pd.to_numeric(_vc_ev['text_length'], errors='coerce') >= 5000)).sum()) if len(_vc_ev) else 0
        if _vc_cap:
            _vc_html.append('<div style="font-family:sans-serif;font-size:12px;color:#9ca3af;margin-bottom:6px">%s</div>'
                            % wi_t('verdict.char_limit', n=_vc_cap))
        if len(_vc_ev) and 'rule_text_changed' in _vc_ev.columns and bool(_vc_ev['rule_text_changed'].fillna(False).astype(bool).any()):
            _vc_html.append('<div style="font-family:sans-serif;font-size:12px;color:#9ca3af">%s</div>' % wi_t('verdict.rule_text_changed'))
    return ''.join(_vc_html)


def sw_project_panel(project_scores):
    """Detector score by project of one worker, collapsed."""
    _PS_MIN = 3      # scored responses a project needs before its share counts
    _ps = project_scores if project_scores is not None else pd.DataFrame()

    def _ps_row(r):
        # The project name opens the worker's responses on the project (Ruben, 2026-12-10); without an EUID, the project itself.
        euid = r.get('euid')
        url = 'https://app.surgehq.ai/projects/%s' % escape(str(r['project_id'])) + ('/results?filter_surgerId=%s' % escape(str(euid)) if euid is not None and not pd.isna(euid) else '')
        n, fl, vl = int(r['scored']), int(r['flagged']), int(r['very_likely'])
        f3n, f3 = int(r['first3_n']), int(r['first3_flagged'])
        share = fl / n if n else 0
        # Yellow from 25%, red from 50%, like the Overview tiles (Ruben, 2026-12-09); only for a project with enough scored responses.
        def tone(x):
            return '#f9fafb' if n < _PS_MIN else '#f87171' if x >= 0.5 else '#facc15' if x >= 0.25 else '#f9fafb'
        color, color3 = tone(share), tone(vl / n if n else 0)
        td = 'border:0;background:transparent;padding:4px 18px 4px 0;font-size:13px;white-space:nowrap'
        return ('<tr style="background:transparent;border:0"><td style="border:0;background:transparent;padding:4px 18px 4px 0;font-size:13px">'
                '<a href="%s" target="_blank" style="color:#60a5fa;text-decoration:none">%s</a></td>'
                '<td style="%s">%s</td><td style="%s;color:%s;font-weight:700">%d%%</td><td style="%s;color:%s">%d%%</td><td style="%s;color:%s">%s</td></tr>'
                % (url, escape(str(r['project_name'] or r['project_id'])), td, format(n, ','), td, color, round(100 * share), td, color3, round(100 * vl / n) if n else 0,
                   td, '#f87171' if (f3n == 3 and f3 == 3) else '#9ca3af', wi_t('projscore.first3.value', f3=f3, n=f3n)))

    def _ps_table(df):
        # box-shadow:none removes the line Hex draws above header cells (Ruben, 2026-12-10).
        th = 'border:0;box-shadow:none;background:transparent;padding:0 18px 4px 0;font-size:12px;font-weight:400;color:#9ca3af;text-align:left;white-space:nowrap'
        return ('<table style="border-collapse:collapse;border:0;margin-top:8px"><tr style="background:transparent;border:0"><th style="%s">%s</th><th style="%s">%s</th>'
                '<th style="%s" title="%s">%s</th><th style="%s" title="%s">%s</th>'
                '<th style="%s" title="%s">%s</th></tr>%s</table>'
                % (th, wi_t('projscore.col.project'), th, wi_t('projscore.col.scored'), th, wi_t('projscore.col.flagged.tip'), wi_t('projscore.col.flagged'),
                   th, wi_t('tiles.above3.tip'), wi_t('projscore.col.above3'), th, wi_t('projscore.col.first3.tip'), wi_t('projscore.col.first3'), ''.join(_ps_row(r) for _, r in df.iterrows())))

    if len(_ps):
        _ps = _ps.assign(_share=_ps['flagged'] / _ps['scored']).sort_values(['_share', 'scored'], ascending=[False, False])
        _ps_big = _ps[_ps['scored'] >= _PS_MIN]
        _ps_hit = _ps_big[_ps_big['_share'] >= 0.5]
        _ps_rest = _ps[~_ps.index.isin(_ps_hit.index)]
        _ps_head = ('<span style="color:#f87171;font-weight:700">%s</span>' if len(_ps_hit) else '<span style="color:#9ca3af">%s</span>') % wi_t('projscore.head', n=len(_ps_hit))
        if not len(_ps_rest):
            _ps_more = ''
        elif len(_ps_hit):
            _ps_more = '<details style="margin-top:8px"><summary style="cursor:pointer;font-size:12px;color:#9ca3af">%s</summary>%s</details>' % (wi_t('prior.show_more', n=len(_ps_rest)), _ps_table(_ps_rest))
        else:
            _ps_more = _ps_table(_ps_rest)   # no flagged project: the open card lists every project directly
        return ('<details style="background:#1f2937;border:1px solid #374151;border-radius:8px;padding:14px 18px;font-family:sans-serif;color:#f9fafb">'
                     '<summary style="cursor:pointer;font-size:14px">%s</summary>'
                     '<div style="font-size:12px;color:#9ca3af;margin-top:8px">%s</div>'
                     '%s%s</details>' % (_ps_head, wi_t('projscore.title', n=_PS_MIN), _ps_table(_ps_hit) if len(_ps_hit) else '', _ps_more))
    else:
        return ''      # always an output: a cell with none shows Hex's "This Python cell has no outputs" box in the app (2026-12-09)
