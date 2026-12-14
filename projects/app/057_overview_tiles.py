# Cell 57: Overview tiles
# type CODE, cellId 01a22cad-85ec-722a-b1a8-6241700fd740
# app tab: Overview

created, last_work = _v(worker_profile, "created_at"), _v(worker_profile, "last_work_at")      # moved here from "Case header" (2026-12-08)
def _tone(value, yellow, red):
    """Text color for a metric: red at/above `red`, yellow at/above `yellow`, else white. Reuse for any metric."""
    if value is None:
        return "#f9fafb"
    return "#f87171" if value >= red else "#facc15" if value >= yellow else "#f9fafb"

def _n(df, col):
    if df is None or len(df) == 0 or col not in df.columns:
        return None
    x = df.iloc[0][col]
    return None if pd.isna(x) else float(x)

zavg, zmed, cnt = _n(ai_scores, "z_avg"), _n(ai_scores, "z_median"), _n(ai_scores, "n")
n_resp, n_sub, n3 = _n(ai_scores, "n_responses"), _n(ai_scores, "n_submitted"), _n(ai_scores, "n_3")
Z_RED = WIS_Z_RED + 0.000001  # red strictly above WIS_Z_RED; yellow from WIS_Z_YELLOW
zband = "" if zavg is None else (wi_t("tiles.zband.very_likely") if zavg > WIS_Z_RED else wi_t("tiles.zband.likely") if zavg >= WIS_Z_YELLOW else wi_t("tiles.zband.nominal"))
earned, pending = _n(earnings_summary, "earned_usd") or 0, _n(earnings_summary, "pending_usd") or 0
ru = _n(untrusted_input, "untrusted_ratio")
exceeds = _n(untrusted_input, "untrusted_exceeds_total") or 0
pg, pg_n = _n(ai_scores, "avg_pangram"), _n(ai_scores, "n_pangram")
# Paste line: the paste hits of the analysis once the worker is analyzed, else every paste signal of the last 6 months (see wi_paste_share in "Case header").
rp, rp_n, rp_analyzed = wi_paste_share(paste_signals, wi_verdict_evidence, wi_verdict_scope)

card = "background:#1f2937;border:1px solid #374151;border-radius:8px;padding:14px 18px;flex:1;min-width:240px;font-family:sans-serif;color:#f9fafb"
big = "font-size:26px;font-weight:700;color:#f9fafb"
sub = "font-size:12px;color:#9ca3af"

warn = f'<div style="margin-top:6px;font-size:12px;color:#fbbf24">{wi_t("tiles.warn_untrusted", n=exceeds)}</div>' if exceeds > 0 else ""

# Link to the CAPS app after the paste signals (Ruben, 2026-12-10): the worker goes into "User ID", the date range is the last 6 months, the project fields are emptied
# (the format is the one Hex writes for "Copy link to published app with current inputs").
_tl_caps_euid = str(globals().get('worker_euid') or '').strip().upper()
_tl_caps = ('' if not _tl_caps_euid else ' <span style="color:#9ca3af">&middot;</span> <a href="https://app.hex.tech/15798ba7-5c1f-47af-861c-d2c680eb19a1/app/019ce706-3b7d-7004-b685-e7b43771ed2c/latest'
            '?_user_id=%%22%s%%22&amp;_date_range=%%226+MONTHs+ago+America/New_York+-+0+DAYs+ago+America/New_York%%22&amp;_project_uuid=%%22%%22&amp;_project_keywords=%%22%%22" '
            'target="_blank" style="color:#60a5fa">%s</a>' % (_tl_caps_euid, wi_t('tiles.paste.caps')))
ai_card = f'''<div style="{card}"><div style="{sub}">{wi_t('tiles.ai.title')}</div>
<div style="display:flex;gap:24px;margin-top:12px;padding-top:10px;border-top:1px solid #374151">
<div title="{wi_t('tiles.z.tip')}" style="cursor:help"><div style="{sub}">{wi_t('tiles.z.label')}</div><div style="{big};color:{_tone(zavg, WIS_Z_YELLOW, Z_RED)}">{wi_t('header.na') if zavg is None else f"{zavg:.2f}"} <span style="font-size:13px;font-weight:400;color:#9ca3af">{zband}</span></div></div>
<div><div style="{sub}">{wi_t('tiles.median')}</div><div style="{big};color:{_tone(zmed, WIS_Z_YELLOW, Z_RED)}">{wi_t('header.na') if zmed is None else f"{zmed:.2f}"}</div></div>
<div><div style="{sub}">{wi_t('tiles.scored')}</div><div style="{big}">{wi_t('header.na') if not n_resp else f"{n_resp:,.0f}"} <span style="font-size:13px;font-weight:400;color:#9ca3af">{wi_t('tiles.of', n=f"{n_sub:,.0f}" if n_sub else wi_t('header.na'))}</span></div></div>
<div title="{wi_t('tiles.above3.tip')}" style="cursor:help"><div style="{sub}">{wi_t('tiles.above3')}</div><div style="{big};color:{_tone(n3 / cnt if cnt else None, WIS_SHARE_YELLOW, WIS_SHARE_RED)}">{wi_t('header.na') if not cnt else f"{n3 / cnt:.0%}"}</div></div></div>
<div style="margin-top:12px;padding-top:10px;border-top:1px solid #374151">
<div style="font-size:13px;color:#f9fafb"><span title="{wi_t('tiles.paste.tip', analyzed=rp_analyzed)}" style="color:#9ca3af;cursor:help">{wi_t('tiles.paste.hits' if rp_analyzed else 'tiles.paste')}</span> <b>{wi_t('header.na') if rp is None else f"{rp:.0%}"}</b>
<span style="color:#9ca3af">{"" if rp is None else wi_t('tiles.n', n=rp_n)}</span>{_tl_caps}</div>
<div style="margin-top:6px;font-size:13px;color:#f9fafb"><span style="color:#9ca3af">{wi_t('tiles.untrusted')}</span> <b style="color:{_tone(ru, WIS_SHARE_YELLOW, WIS_SHARE_RED)}">{wi_t('header.na') if ru is None else f"{ru:.1%}"}</b></div>
<div title="{wi_t('tiles.pangram.tip')}" style="margin-top:6px;font-size:13px;color:#f9fafb;cursor:help"><span style="color:#9ca3af">{wi_t('tiles.pangram')}</span> {'<span style="color:#9ca3af">' + wi_t('tiles.pangram.none') + '</span>' if not pg_n or pg is None else f"<b>{pg:.2f}</b> <span style='color:#9ca3af'>{wi_t('tiles.n', n=pg_n)}</span>"}</div>
{warn}</div></div>'''

def _when(label, ts):
    # relative time prominent, absolute date muted underneath
    rel = _ago(ts) if ts is not None else wi_t("header.na")
    return (f'<div style="min-width:96px"><div style="{sub}">{label}</div>'
            f'<div style="font-size:16px;font-weight:600;color:#f9fafb">{rel}</div>'
            f'<div style="{sub}">{_date(ts) if ts is not None else ""}</div></div>')

earn_card = f'''<div style="{card}"><div style="{sub}">{wi_t('tiles.activity')}</div>
<div style="display:flex;gap:24px;margin-top:12px;padding-top:10px;border-top:1px solid #374151;">
<div><div style="{sub}">{wi_t('tiles.earned')}</div><div style="{big}">{wi_t('tiles.usd', n=earned)}</div></div>
<div><div style="{sub}">{wi_t('tiles.pending')}</div><div style="{big}">{wi_t('tiles.usd', n=pending)}</div></div></div>
<div style="display:flex;gap:20px;flex-wrap:wrap;margin-top:12px;padding-top:10px;border-top:1px solid #374151">
<div style="display:flex;gap:20px;flex-wrap:nowrap">{_when(wi_t('tiles.created'), created)}{_when(wi_t('tiles.last_work'), last_work)}</div></div></div>'''



display(HTML(f'<div style="display:flex;gap:16px;flex-wrap:wrap">{ai_card}{earn_card}</div>'))
