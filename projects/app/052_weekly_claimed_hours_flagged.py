# Cell 52: Weekly claimed hours (flagged)
# type CODE, cellId b4e4cacc-2e6b-490c-a9b6-8c56671c33ea
# app tab: Overview

import plotly.graph_objects as _wgo

# Weekly claimed hours, bars colored like the Overview cards: gray normal, yellow 60h+, red 80h+.
def _weekly_color(h):
    return "#f87171" if h >= WIS_WEEK_HOURS_RED else "#facc15" if h >= WIS_WEEK_HOURS_YELLOW else "#6b7280"

_w = weekly_work.copy() if weekly_work is not None else None
if _w is None or len(_w) == 0:
    print(wi_t("weekly.empty"))
else:
    _fig = _wgo.Figure(_wgo.Bar(
        x=_w["week"], y=_w["hours"], marker_color=[_weekly_color(h) for h in _w["hours"]],
        customdata=_w["entries"],
        hovertemplate=wi_t("weekly.hover") + "<extra></extra>",
    ))
    _fig.add_hline(y=40, line_dash="dot", line_color="rgba(255,255,255,0.35)",
                   annotation_text=wi_t("weekly.fulltime_line"), annotation_position="top left",
                   annotation_font=dict(size=10, color="rgba(255,255,255,0.5)"))
    _fig.update_layout(
        template="plotly_dark", autosize=True, height=260, bargap=0.15, showlegend=False,
        title=dict(text=wi_t("weekly.chart_title") + " <span style='font-size:11px;color:#9ca3af'>" + wi_t("weekly.chart_legend") + "</span>", font=dict(size=14)),
        margin=dict(l=40, r=16, t=44, b=30), paper_bgcolor="#1f2937", plot_bgcolor="#1f2937",
        yaxis=dict(title="", gridcolor="#374151"), xaxis=dict(title="", gridcolor="#374151"),
    )
    _fig.show()
