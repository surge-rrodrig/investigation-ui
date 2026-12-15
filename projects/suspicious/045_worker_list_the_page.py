# Cell 45: Worker list: the page
# type CODE, cellId 1dad288f-d40c-5f46-aabc-6296d81bd5f7
# app tab: Overview

# The list: a summary line, then one block per worker on the page: identity, chips, key numbers, prior verdicts, the detector score by project (collapsed) and the
# analysis ("Disallowed AI use" open, the other sections collapsed). Everything is drawn by this one cell from the queries above, which each read all the page's workers at once.
# Red flags only, as in the one-worker app. Chips for linked accounts, referrals and IP lookups are not shown here (they need a query per worker); open the worker.
import pandas as pd
from html import escape
from IPython.display import HTML, display

def _sw_groups(df, key):
    """A result with one or more rows per worker -> {worker: that worker's rows}."""
    if df is None or not len(df) or key not in df.columns:
        return {}
    return {str(k): g.drop(columns=[key]).reset_index(drop=True) for k, g in df.groupby(df[key].astype(str))}

def _sw_when(ts):
    t = wi_pt(ts)
    return wi_t('bulk.when', day='%s %d' % (t.strftime('%b'), t.day), clock='%d:%02d %s' % ((t.hour % 12) or 12, t.minute, 'AM' if t.hour < 12 else 'PM'))

def _sw_has(x):
    return x is not None and not (isinstance(x, float) and pd.isna(x)) and x is not pd.NaT and str(x) not in ('', 'None', 'NaT', 'nan')

_sw_g_user = {name: _sw_groups(df, 'user_id') for name, df in (
    ('identity', sw_identity), ('ai_scores', sw_ai_scores), ('project_scores', sw_project_scores), ('admin_actions', sw_admin_actions), ('teams', sw_teams),
    ('platform_flags', sw_platform_flags), ('agent_inputs', sw_agent_inputs), ('input_ratios', sw_input_ratios), ('activity', sw_activity),
    ('recent_work', sw_recent_work_q), ('recent_time', sw_recent_time))}
_sw_g_euid = {name: _sw_groups(df, 'euid') for name, df in (('evidence', sw_evidence), ('scope', sw_scope), ('style', sw_style), ('dd_tasks', sw_dd_tasks),
    ('owners', sw_owners), ('dd_worker', sw_dd_worker), ('dd_replay', sw_dd_replay))}
_sw_status = {str(r['euid']): r for r in (sw_status_q.to_dict('records') if sw_status_q is not None and len(sw_status_q) else [])}

def _sw_state(euid):
    """(state, line): state is analyzed, running, queued, failed or none; line says it in words."""
    s = _sw_status.get(euid)
    if s is None:
        return 'none', wi_t('bulk.status.none')
    covered = (wi_t('bulk.status.analyzed', when=_sw_when(s['analyzed_at']), start=str(s['covered_from_date'])[:10], end=str(s['covered_to_date'])[:10])
               if _sw_has(s.get('analyzed_at')) else '')
    st = s.get('req_status')
    if st == 'running':
        return 'running', ' · '.join(x for x in [wi_t('bulk.status.running', when=_sw_when(s['started_at'])), covered] if x)
    if st == 'pending':
        return 'queued', ' · '.join(x for x in [wi_t('bulk.status.queued', when=_sw_when(s['requested_at'])), covered] if x)
    if st == 'failed':
        return 'failed', ' · '.join(x for x in [wi_t('bulk.status.failed', error=escape(str(s.get('error') or wi_t('request.status.no_reason')))), covered] if x)
    return ('analyzed', covered) if covered else ('none', wi_t('bulk.status.none'))

def _sw_recent(work, time_reports, euid):
    """The collapsed Recent work section of one worker (Ruben, 2026-12-10). The one-worker app's list pages its days with a script that finds them by element id,
    so each worker's copy gets ids of its own."""
    work = work[work['response_id'].notna()].reset_index(drop=True) if work is not None and len(work) else None      # a worker with only hidden rows has one empty row
    html = sw_recent_work(work, time_reports)
    for token in ('rw-day', 'rw-prev', 'rw-next', 'rw-pos', 'rw-nav'):
        html = html.replace(token, '%s-%s' % (token, euid))
    return html

def _sw_summary(evidence, scope, g, e, ratios, admin, ident):
    """The collapsed evidence summary of one worker, under the chips (Ruben, 2026-12-10). Its "Copy as" buttons find their texts by element id, so each worker's copy
    gets ids of its own. Linked accounts and referrals are not loaded in this app (None)."""
    html = sw_evidence_summary(evidence, scope, g('ai_scores'), g('project_scores'), ratios, ratios, g('platform_flags'), g('agent_inputs'), g('teams'), None, None, admin,
                               ident, g('activity'), e('owners'), e('dd_worker'), e('dd_replay'))
    if not html:
        return ''
    euid = str(ident.iloc[0]['euid'])
    for token in ('es-copy', 'es-b-md', 'es-b-rich', 'es-b-sheet', 'es-msg', 'es-t-md', 'es-t-rich', 'es-t-sheet', 'es-t-sheet-txt', 'es-t-txt', 'es-fb'):
        html = html.replace('"%s"' % token, '"%s-%s"' % (token, euid))
    return '<div style="margin-top:10px">%s</div>' % html

def _sw_gap(html):
    """A section with the same 12 px below it as the other sections (the project section has no bottom margin of its own)."""
    return ('<div style="margin-bottom:12px">%s</div>' % html) if html else ''

_SW_STATE_COLOR = {'analyzed': '#9ca3af', 'running': '#93c5fd', 'queued': '#93c5fd', 'failed': '#f87171', 'none': '#facc15'}

def _sw_worker(row):
    euid, uid = str(row['euid']), str(row['user_id'])
    g = lambda name: _sw_g_user[name].get(uid)
    e = lambda name: _sw_g_euid[name].get(euid)
    state, line = _sw_state(euid)
    rank = wi_t('bulk.worker.rank', rank=int(row['list_rank'])) if _sw_has(row.get('list_rank')) else ''
    meta = ('<div style="font-family:sans-serif;font-size:13px;padding:8px 2px 10px 2px;display:flex;flex-wrap:wrap;column-gap:18px;row-gap:4px;align-items:baseline">'
            '%s<span style="color:%s">%s</span><a href="%s" target="_blank" style="color:#60a5fa;font-weight:700">%s &rarr;</a></div>'
            % (('<span style="color:#9ca3af">%s</span>' % rank) if rank else '', _SW_STATE_COLOR[state], line, escape(SW_APP_URL % euid), wi_t('bulk.worker.open')))
    ident = g('identity')
    if ident is None:      # no profile row: still show the EUID
        ident = pd.DataFrame([{'euid': euid}])
    admin = g('admin_actions')
    ev, _low = _aa_events(admin) if admin is not None and len(admin) else ([], [])
    ratios = g('input_ratios')
    # A run records the worker and their tasks early and saves the evidence at its end. In between, the card would say "no hard evidence" (Ruben, 2026-12-10):
    # while the request is running and no evidence is saved yet, the card is left out (no scope row = nothing shown); the status line above says the analysis is running.
    evidence = e('evidence')
    in_progress = state == 'running' and (evidence is None or not len(evidence))
    parts = [sw_header(ident), meta,
             sw_chips(ratios, None, ratios, g('ai_scores'), g('platform_flags'), g('agent_inputs'), None, None, None, admin, g('teams'), evidence, None if in_progress else e('scope')),
             _sw_summary(evidence, None if in_progress else e('scope'), g, e, ratios, admin, ident),
             '<div style="height:10px"></div>',
             sw_hits(g('ai_scores'), g('activity')),
             sw_prior_verdicts(ev, g('teams')),
             _sw_gap(sw_project_panel(g('project_scores'))),
             sw_verdict_card(evidence, None if in_progress else e('scope'), e('style'), e('dd_tasks')),
             _sw_recent(g('recent_work'), g('recent_time'), euid)]
    return ('<div style="border:1px solid #4b5563;border-radius:10px;padding:14px;margin-bottom:26px;background:#111827">%s</div>' % ''.join(p or '' for p in parts)), state

_sw_cards = [_sw_worker(r) for r in sw_page_rows]
_sw_states = [_sw_state(str(r['euid']))[0] for r in sw_all]
_sw_notes = [wi_t('bulk.list.pasted', n=len(sw_all)) if sw_has_ids and sw_all else wi_t('bulk.list.empty') if sw_has_ids else wi_t('bulk.list.hot', n=len(sw_all))]
if sw_not_found:
    _sw_notes.append(wi_t('bulk.list.not_found', ids=', '.join(escape(t.upper()) for t in sw_not_found[:20]) + (' …' if len(sw_not_found) > 20 else '')))
if sw_bad_tokens:
    _sw_notes.append(wi_t('bulk.list.bad', ids=', '.join(escape(str(t)[:40]) for t in sw_bad_tokens[:10]) + (' …' if len(sw_bad_tokens) > 10 else '')))
if sw_tokens_cut:
    _sw_notes.append(wi_t('bulk.list.cut', max=SW_MAX_IDS, n=sw_tokens_cut))
_sw_top = ('<div style="background:#1f2937;border:1px solid #374151;border-radius:8px;padding:12px 18px;font-family:sans-serif;color:#f9fafb;margin-bottom:18px">'
           '%s<div style="font-size:15px;font-weight:700">%s</div><div style="font-size:14px;font-weight:700;color:#93c5fd;margin-top:6px">%s</div><div style="font-size:13px;color:#d1d5db;margin-top:4px">%s</div><div style="font-size:12px;color:#9ca3af;margin-top:4px">%s</div></div>'
           % (('<div style="font-size:14px;color:#facc15;margin-bottom:8px">%s</div>' % escape(sw_request_msg)) if sw_request_msg else '',
              wi_t('bulk.summary', analyzed=_sw_states.count('analyzed'), running=_sw_states.count('running'), queued=_sw_states.count('queued'), failed=_sw_states.count('failed'), none=_sw_states.count('none')),
              sw_position_text, ' '.join(_sw_notes), wi_t('bulk.as_of', when=_sw_when(pd.Timestamp.now(tz='UTC')))))
# Which workers are shown is said above the list (in the summary) and again below it, next to each pair of page buttons.
_sw_bottom = ('<div style="font-family:sans-serif;font-size:14px;font-weight:700;color:#6b7280;padding:2px 2px 8px 2px">%s</div>' % sw_position_text) if sw_position_text else ''
display(HTML(_sw_top + ''.join(c for c, _ in _sw_cards) + _sw_bottom))
