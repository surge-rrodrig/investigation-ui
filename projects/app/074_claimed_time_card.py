# Cell 74: Claimed time card
# type CODE, cellId 5d0f6f0a-7c1e-4b52-9a61-3e2a1c9b7d12
# app tab: Overview

# Claimed time card (2026-12-08): everything on the Overview that needs the Timeline components, which run last because their queries are the slowest:
# peak 48h and longest stretch (from "Work intensity"), the sleep chip and the sleep sentence. Worker-local time, like the Timeline tab.
import pandas as pd
from html import escape
from IPython.display import HTML, display

def _span(a, b):
    return f"{a:%b %d}" + ("" if a.date() == b.date() else f"–{b:%b %d}")

def _intensity_row(wi):
    if not wi:
        return ""
    W = "color:#f9fafb;font-size:16px;font-weight:600"
    peak = (f'<div style="min-width:96px"><div style="{sub}">{wi_t("claimed.peak.label")}</div>'
            f'<div style="{W};color:{_tone(wi["peak_hours"], 32.0001, 40)}">{wi_t("claimed.hours_1", h=wi["peak_hours"])} <span style="{sub}">{wi_t("claimed.peak.of", w="<48" if wi["peak_partial"] else "48")}</span></div>'
            f'<div style="{sub}">{_span(wi["peak_start"], wi["peak_end"])}</div></div>')
    stretch = (f'<div style="min-width:96px"><div style="{sub}">{wi_t("claimed.stretch.label", rest=wi["rest_h"])}</div>'
               f'<div style="{W};color:{_tone(wi["stretch_hours"], 20, 30)}">{wi_t("claimed.hours_0", h=wi["stretch_hours"])} <span style="{sub}">· {wi_t("claimed.stretch.worked", h=wi["stretch_worked"])}</span></div>'
               f'<div style="{sub}">{_span(wi["stretch_start"], wi["stretch_end"])}</div></div>')
    return peak + stretch

_ct_sub = "font-size:12px;color:#9ca3af"
_ct_sleep = ""
if sleep_episodes is not None and sleep_episodes > 1:
    _ct_sleep = _chip(wi_t("claimed.chip.no_sleep"), RED) + '<span style="font-size:14px;color:#f9fafb">%s</span>' % wi_t("claimed.sleep.periods", n=int(sleep_episodes))
elif sleep_episodes is not None and sleep_episodes == 1:
    _ct_sleep = _chip(wi_t("claimed.chip.sleep_deprived"), YEL)
_ct_row = _intensity_row(work_intensity)
if _ct_row or _ct_sleep:
    display(HTML('<div style="background:#1f2937;border:1px solid #374151;border-radius:8px;padding:14px 18px;font-family:sans-serif;color:#f9fafb">'
                 '<div style="%s">%s</div>%s%s</div>' % (
                     _ct_sub, wi_t("claimed.title"),
                     ('<div style="display:flex;gap:20px;flex-wrap:wrap;margin-top:12px;padding-top:10px;border-top:1px solid #374151">%s</div>' % _ct_row) if _ct_row else '',
                     ('<div style="margin-top:12px;padding-top:10px;border-top:1px solid #374151">%s</div>' % _ct_sleep) if _ct_sleep else '')))
else:
    display(HTML('<div></div>'))
