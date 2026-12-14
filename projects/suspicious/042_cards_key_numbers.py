# Cell 42: Cards: key numbers
# type CODE, cellId acb55bc9-dc83-5e1c-83b1-0e29e9ad934d

# Key numbers of one worker: the AI-detection z-score, the share of scored responses above 3, the number of scored responses, pending earnings and the time of the last work.
# The same numbers and colors as the one-worker app's AI analysis tile: yellow from 2.1 (z) or 25% (share), red above 3 or from 50%.
# The projects that stand out are in the collapsed "Detector score by project" section below the prior verdicts.
import pandas as pd
from html import escape

def _sw_tone(value, yellow, red):
    if value is None:
        return '#f9fafb'
    return '#f87171' if value >= red else '#facc15' if value >= yellow else '#f9fafb'

def _sw_num(df, col):
    if df is None or len(df) == 0 or col not in df.columns:
        return None
    x = df.iloc[0][col]
    return None if pd.isna(x) else float(x)

def sw_hits(ai_scores, activity=None):
    zavg, cnt, n3, n_resp = (_sw_num(ai_scores, c) for c in ('z_avg', 'n', 'n_3', 'n_responses'))
    share3 = (n3 / cnt) if cnt else None
    sub, big = 'font-size:12px;color:#9ca3af', 'font-size:22px;font-weight:700'
    def tile(label, value, color, tip='', under=''):
        return ('<div%s style="min-width:110px%s"><div style="%s">%s</div><div style="%s;color:%s">%s</div>%s</div>'
                % ((' title="%s"' % escape(tip)) if tip else '', ';cursor:help' if tip else '', sub, label, big, color, value, ('<div style="%s">%s</div>' % (sub, under)) if under else ''))
    tiles = [tile(wi_t('tiles.z.label'), wi_t('header.na') if zavg is None else '%.2f' % zavg, _sw_tone(zavg, WIS_Z_YELLOW, WIS_Z_RED + 0.000001), wi_t('tiles.z.tip')),
             tile(wi_t('tiles.above3'), wi_t('header.na') if share3 is None else '%.0f%%' % (100 * share3), _sw_tone(share3, WIS_SHARE_YELLOW, WIS_SHARE_RED), wi_t('tiles.above3.tip')),
             tile(wi_t('bulk.hits.scored'), wi_t('header.na') if not n_resp else format(int(n_resp), ','), '#f9fafb')]
    # Pending earnings and last work (Ruben, 2026-12-10), worded as in the one-worker app's Activity tile.
    pending, last_work = _sw_num(activity, 'pending_usd'), _v(activity, 'last_work_at')
    tiles += [tile(wi_t('tiles.pending'), wi_t('tiles.usd', n=pending or 0), '#f9fafb'),
              tile(wi_t('tiles.last_work'), _ago(last_work) if last_work is not None else wi_t('header.na'), '#f9fafb', under=_date(last_work) if last_work is not None else '')]
    return ('<div style="background:#1f2937;border:1px solid #374151;border-radius:8px;padding:12px 18px;font-family:sans-serif;color:#f9fafb;margin-bottom:12px">'
            '<div style="display:flex;gap:28px;flex-wrap:wrap">%s</div></div>' % ''.join(tiles))
