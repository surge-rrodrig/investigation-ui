# Cell 30: Prior verdicts
# type CODE, cellId 6b2f4d81-3c5a-4e7b-9d0c-1a2b3c4d5e02
# app tab: Overview

# Prior verdicts (team logbook, "LLM Investigation Signals": prior verdicts first). What people and the platform's admins already decided about this worker, newest first:
# admin blocks, bans and warnings, negative flags with their note, notes that speak of a concern, and the flagged or cleared teams. Reads the entries the cell "Admin actions list"
# builds (_aa_ev) and suspicious_teams. Shown under the header card; nothing is shown when there is nothing on record.
import re as _pv_re
import pandas as pd
from html import escape
from IPython.display import HTML, display

_PV_NOTE = _pv_re.compile(r'llm|\bai\b|chat ?gpt|\bgpt\b|claude|gemini|cheat|paste|inflat|investigat|fraud|suspicious|suspect|warn|\bban|block|duplicate|multiple accounts|plagiar', _pv_re.I)
_PV_KIND = {'confirmed': wi_t('prior.kind.confirmed'), 'detector_high': wi_t('prior.kind.detector_high'), 'detector_mid': wi_t('prior.kind.detector_mid'), 'suspected': wi_t('prior.kind.suspected'), 'cleared': wi_t('prior.kind.cleared')}

def _pv_is(e):
    if e['cat'] == 'Enforcement':
        return (e['admin_reason'] or e['rcode'] == 0) and e['code'] in ('site_block', 'soft_ban', 'system_warning', 'project_block', 'site_block_removed')      # reason_code 0: "Admin action"
    if e['cat'] == 'Flag':
        return True
    return bool(_PV_NOTE.search(e['detail'] or ''))

_pv_ev = [e for e in _aa_ev if _pv_is(e)]
_pv_teams = suspicious_teams if suspicious_teams is not None else pd.DataFrame()
_pv_html = ''
if _pv_ev or len(_pv_teams):
    _pv_body = ''.join(_aa_line(e) for e in _pv_ev[:4])
    if len(_pv_ev) > 4:
        _pv_body += '<details style="margin-top:6px"><summary style="cursor:pointer;font-size:12px;color:#9ca3af">%s</summary>%s</details>' % (wi_t('prior.show_more', n=len(_pv_ev) - 4), ''.join(_aa_line(e) for e in _pv_ev[4:]))
    if len(_pv_teams):
        _pv_body += '<div style="border-left:3px solid #6b7280;padding:4px 0 4px 12px;margin:10px 0;font-size:14px;line-height:1.6">%s</div>' % wi_t('prior.teams', teams='; '.join(
            '%s <span style="color:#9ca3af">%s</span>' % (escape(str(r['team_name'])), wi_t('prior.team_meta', kind=_PV_KIND.get(r['kind'], str(r['kind'])),
                                                                                                                     added=None if pd.isna(r['added_at']) else wi_pt(r['added_at']).strftime('%b %-d, %Y')))
            for _, r in _pv_teams.iterrows()))
    _pv_n = len(_pv_ev) + len(_pv_teams)      # every entry and every team counts
    _pv_html = ('<details open style="background:#1f2937;border:1px solid #374151;border-radius:8px;padding:14px 18px;font-family:sans-serif;color:#f9fafb;margin-bottom:12px">'
                '<summary style="cursor:pointer;font-size:14px;font-weight:700">%s <span style="font-weight:400;font-size:12px;color:#9ca3af">&mdash; %s</span></summary>%s</details>'
                % (wi_t('prior.title'), wi_t('prior.n_on_record', n=_pv_n), _pv_body))
display(HTML(_pv_html))
