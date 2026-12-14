# Cell 50: Detector score by project panel
# type CODE, cellId 68633699-3c0b-4d2a-9548-9fac3de41823
# app tab: Overview

# Detector score by project (Overview). Reads project_scores (SQL cell "Detector score by project"). Red flags only: projects with 3 or more scored responses of which
# half or more are flagged (z >= 2.1) are listed; every other project sits behind "Show N more". Nothing is shown for a worker with no scored responses.
# The card is collapsed by default: only the headline shows until it is clicked.
import pandas as pd
from html import escape
from IPython.display import HTML, display

_PS_MIN = WIS_Z_PROJECT_MIN_SCORED      # scored responses a project needs before its share counts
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
        return '#f9fafb' if n < _PS_MIN else '#f87171' if x >= WIS_SHARE_RED else '#facc15' if x >= WIS_SHARE_YELLOW else '#f9fafb'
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
    _ps_hit = _ps_big[_ps_big['_share'] >= WIS_SHARE_RED]
    _ps_rest = _ps[~_ps.index.isin(_ps_hit.index)]
    _ps_head = ('<span style="color:#f87171;font-weight:700">%s</span>' if len(_ps_hit) else '<span style="color:#9ca3af">%s</span>') % wi_t('projscore.head', n=len(_ps_hit))
    if not len(_ps_rest):
        _ps_more = ''
    elif len(_ps_hit):
        _ps_more = '<details style="margin-top:8px"><summary style="cursor:pointer;font-size:12px;color:#9ca3af">%s</summary>%s</details>' % (wi_t('prior.show_more', n=len(_ps_rest)), _ps_table(_ps_rest))
    else:
        _ps_more = _ps_table(_ps_rest)   # no flagged project: the open card lists every project directly
    display(HTML('<details style="background:#1f2937;border:1px solid #374151;border-radius:8px;padding:14px 18px;font-family:sans-serif;color:#f9fafb">'
                 '<summary style="cursor:pointer;font-size:14px">%s</summary>'
                 '<div style="font-size:12px;color:#9ca3af;margin-top:8px">%s</div>'
                 '%s%s</details>' % (_ps_head, wi_t('projscore.title', n=_PS_MIN), _ps_table(_ps_hit) if len(_ps_hit) else '', _ps_more)))
else:
    display(HTML(''))      # always an output: a cell with none shows Hex's "This Python cell has no outputs" box in the app (2026-12-09)
