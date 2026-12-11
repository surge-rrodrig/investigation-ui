# Cell 41: Cards: key numbers
# type CODE, cellId acb55bc9-dc83-5e1c-83b1-0e29e9ad934d

# Key numbers of one worker: the AI-detection z-score, the share of scored responses above 3, pending earnings, the time of the last work, and the projects that stand out (half or more of the scored
# responses flagged, or the first three scored responses all flagged). The same numbers and colors as the one-worker app's AI analysis tile and
# "Detector score by project" card: yellow from 2.1 (z) or 25% (share), red above 3 or from 50%. The project lines are shown only when there is a project to name.
import pandas as pd
from html import escape

SW_HITS_MIN = 3        # scored responses a project needs before its share counts (as in "Detector score by project")
SW_HITS_NAMES = 3      # projects named per line

def _sw_tone(value, yellow, red):
    if value is None:
        return '#f9fafb'
    return '#f87171' if value >= red else '#facc15' if value >= yellow else '#f9fafb'

def _sw_num(df, col):
    if df is None or len(df) == 0 or col not in df.columns:
        return None
    x = df.iloc[0][col]
    return None if pd.isna(x) else float(x)

def sw_hits(ai_scores, project_scores, activity=None):
    zavg, cnt, n3, n_resp = (_sw_num(ai_scores, c) for c in ('z_avg', 'n', 'n_3', 'n_responses'))
    share3 = (n3 / cnt) if cnt else None
    sub, big = 'font-size:12px;color:#9ca3af', 'font-size:22px;font-weight:700'
    def tile(label, value, color, tip='', under=''):
        return ('<div%s style="min-width:110px%s"><div style="%s">%s</div><div style="%s;color:%s">%s</div>%s</div>'
                % ((' title="%s"' % escape(tip)) if tip else '', ';cursor:help' if tip else '', sub, label, big, color, value, ('<div style="%s">%s</div>' % (sub, under)) if under else ''))
    tiles = [tile(wi_t('tiles.z.label'), wi_t('header.na') if zavg is None else '%.2f' % zavg, _sw_tone(zavg, 2.1, 3.000001), wi_t('tiles.z.tip')),
             tile(wi_t('tiles.above3'), wi_t('header.na') if share3 is None else '%.0f%%' % (100 * share3), _sw_tone(share3, 0.25, 0.5), wi_t('tiles.above3.tip')),
             tile(wi_t('bulk.hits.scored'), wi_t('header.na') if not n_resp else format(int(n_resp), ','), '#f9fafb')]
    # Pending earnings and last work (Ruben, 2026-12-10), worded as in the one-worker app's Activity tile.
    pending, last_work = _sw_num(activity, 'pending_usd'), _v(activity, 'last_work_at')
    tiles += [tile(wi_t('tiles.pending'), wi_t('tiles.usd', n=pending or 0), '#f9fafb'),
              tile(wi_t('tiles.last_work'), _ago(last_work) if last_work is not None else wi_t('header.na'), '#f9fafb', under=_date(last_work) if last_work is not None else '')]
    lines = []
    ps = project_scores if project_scores is not None else pd.DataFrame()
    if len(ps):
        ps = ps.assign(_share=ps['flagged'] / ps['scored']).sort_values(['_share', 'scored'], ascending=[False, False])
        def names(df):
            return ', '.join('<a href="https://app.surgehq.ai/projects/%s%s" target="_blank" style="color:#60a5fa;text-decoration:none">%s</a>' % (
                escape(str(r['project_id'])), ('/results?filter_surgerId=%s' % escape(str(r['euid']))) if r.get('euid') is not None and not pd.isna(r.get('euid')) else '', wi_t('bulk.hits.project', name=escape(str(r['project_name'] or r['project_id'])), flagged=int(r['flagged']), scored=int(r['scored'])))
                for _, r in df.head(SW_HITS_NAMES).iterrows())
        half = ps[(ps['scored'] >= SW_HITS_MIN) & (ps['_share'] >= 0.5)]
        first3 = ps[(ps['first3_n'] == 3) & (ps['first3_flagged'] == 3)]
        for key, df in (('bulk.hits.projects', half), ('bulk.hits.first3', first3)):
            if len(df):
                lines.append('<div style="font-size:13px;margin-top:6px;color:#f87171;line-height:1.5">%s</div>' % wi_t(key, n=len(df), names=names(df), more=max(0, len(df) - SW_HITS_NAMES)))
    return ('<div style="background:#1f2937;border:1px solid #374151;border-radius:8px;padding:12px 18px;font-family:sans-serif;color:#f9fafb;margin-bottom:12px">'
            '<div style="display:flex;gap:28px;flex-wrap:wrap">%s</div>%s</div>' % (''.join(tiles), ''.join(lines)))
