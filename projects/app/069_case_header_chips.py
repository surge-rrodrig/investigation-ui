# Cell 69: Case header: chips
# type CODE, cellId 5d0f6f0a-7c1e-4b52-9a61-3e2a1c9b7d11
# app tab: Overview

# The case header's chips (2026-12-08: a cell of their own, below the identity strip, so the strip does not wait for the ten results read here).
# Helpers and colors come from "Case header". The sleep chip is in "Claimed time card", which waits for the Timeline.
import pandas as pd
from html import escape
from IPython.display import HTML, display

ratio_u = _v(untrusted_input, "untrusted_ratio")
z = _v(case_summary, "ai_detection_z")
_ratio_p_share = wi_paste_share(paste_signals, wi_verdict_evidence, wi_verdict_scope)      # the paste hits of the analysis once the worker is analyzed
ratio_p, _ratio_p_analyzed = _ratio_p_share[0], _ratio_p_share[2]

chips = []
# Red chips first, then yellow, then green (Ruben, 2026-12-09); within a color, the order below.
_chip_rank = {}
def _chip_ranked(text, color, *tip):
    html = _chip(text, color, *tip)
    _chip_rank[html] = {RED: 0, YEL: 1}.get(color, 2)
    return html
if ratio_u is not None and ratio_u >= WIS_SHARE_RED: chips.append(_chip_ranked(wi_t("chips.untrusted_input"), RED))
elif ratio_u is not None and ratio_u >= WIS_SHARE_YELLOW: chips.append(_chip_ranked(wi_t("chips.untrusted_input"), YEL))
# AI detection: mean review_kind 19 z-score (same source as the Overview AI card); 2.1-3 likely, > 3 very likely
ai_z = _v(ai_scores, "z_avg")
if ai_z is not None and ai_z > WIS_Z_RED: chips.append(_chip_ranked(wi_t("chips.llm_very_likely"), RED))
elif ai_z is not None and ai_z >= WIS_Z_YELLOW: chips.append(_chip_ranked(wi_t("chips.llm_likely"), YEL))
if ratio_p is not None:
    _ratio_p_tip = wi_t("chips.paste_signals.tip", analyzed=_ratio_p_analyzed, pct=round(100 * ratio_p))
    if ratio_p >= WIS_SHARE_RED: chips.append(_chip_ranked(wi_t("chips.paste_signals"), RED, _ratio_p_tip))
    elif ratio_p >= WIS_SHARE_YELLOW: chips.append(_chip_ranked(wi_t("chips.paste_signals"), YEL, _ratio_p_tip))

# Platform detector flags (all time, read live): a chip each when the autotyper or AI-agent detector ever fired.
for _pf_col in ("autotyper", "ai_agent"):
    _pf_n = _v(platform_flags, _pf_col + "_n")
    if _pf_n:
        _pf_tip = wi_t("chips.detector_fired", n=int(_pf_n), date=_date(_v(platform_flags, _pf_col + "_last")))
        if _pf_col == "ai_agent":      # the flag fires on presence alone: say how many inputs the agent drove (cell "AI agent inputs")
            _pf_dn, _pf_de = _v(ai_agent_inputs, "driven_n") or 0, _v(ai_agent_inputs, "driven_events") or 0
            _pf_tip += ("\n" + wi_t("chips.agent_drove", inputs=int(_pf_de), responses=int(_pf_dn))) if _pf_dn else "\n" + wi_t("chips.agent_none")
        chips.append(_chip_ranked(wi_t("chips.autotyper" if _pf_col == "autotyper" else "chips.ai_agent", n=int(_pf_n)), RED, _pf_tip))
# Linked accounts and referrals (Linked accounts tab): a chip when a linked account, the referrer or a referred worker is blocked, soft-banned or on a cheating or detector-High team.
def _red_n(df, direction=None):
    if df is None or not len(df) or "red_flag" not in df.columns:
        return 0
    if direction is not None:
        df = df[df["direction"] == direction]
    return int(df["red_flag"].astype(bool).sum())
if _red_n(linked_accounts):
    chips.append(_chip_ranked(wi_t("chips.linked_flagged", n=_red_n(linked_accounts)), RED, wi_t("chips.linked_flagged.tip")))
if _red_n(referrals, "referred_by"):
    chips.append(_chip_ranked(wi_t("chips.referred_by_flagged"), RED, wi_t("chips.referred_by_flagged.tip")))
if _red_n(referrals, "referred"):
    chips.append(_chip_ranked(wi_t("chips.referred_flagged", n=_red_n(referrals, "referred")), YEL, wi_t("chips.referred_flagged.tip")))
# IP lookup (Linked accounts tab): a chip when a signup or sign-in IP is marked Tor (red) or VPN (yellow) by the platform's IP lookup. "Proxy" alone gets no chip (1 in 4 approved workers).
if worker_ips is not None and len(worker_ips):
    # Apple's iCloud Private Relay (a Safari setting) is marked VPN by the lookup: no chip for it; it is still listed on the tab.
    _ipc = worker_ips[worker_ips["tor"].astype(bool) | ((worker_ips["vpn"].astype(bool) | worker_ips["active_vpn"].astype(bool)) & ~worker_ips["isp"].fillna("").str.contains("iCloud Private Relay", case=False))]
    if len(_ipc):
        def _ipc_line(r):
            kind = wi_t("linkedpanel.ip.tor") if bool(r["tor"]) else wi_t("linkedpanel.ip.vpn")
            date = _date(r["looked_up_at"]) if not pd.isna(r["looked_up_at"]) else wi_t("header.na")
            return wi_t("chips.ip.tip_line", used_for=r["used_for"], kind=kind, isp=r["isp"] if isinstance(r.get("isp"), str) else None, date=date)
        _ipc_tip = "\n".join(_ipc_line(r) for _, r in _ipc.iterrows())
        if _ipc["tor"].astype(bool).any():
            chips.append(_chip_ranked(wi_t("chips.ip.tor"), RED, _ipc_tip))
        else:
            chips.append(_chip_ranked(wi_t("chips.ip.vpn"), YEL, _ipc_tip))      # the "check" caveat is in the Linked accounts section (IP addresses), not in the tooltip (Ruben, 2026-12-09)
# Prior LLM note (Admin actions tab): a profile note that mentions LLM use or carries the [llm-investigation] tag. Yellow (Ruben, 2026-12-07); newest note in the tooltip.
if admin_actions is not None and len(admin_actions):
    _pn = admin_actions[(admin_actions["category"] == "Note") & admin_actions["detail"].fillna("").str.contains(r"\bllms?\b|llm-investigation", case=False, regex=True)]
    if len(_pn):
        _pn0 = _pn.sort_values("event_at", ascending=False).iloc[0]
        _pn_tip = wi_t("chips.prior_llm_note.tip", n=len(_pn), date=_date(_pn0["event_at"]), name=_pn0["actor_name"] if isinstance(_pn0.get("actor_name"), str) else None)
        chips.append(_chip_ranked(wi_t("chips.prior_llm_note", n=len(_pn), date=_date(_pn0["event_at"])), YEL,
                           _pn_tip + "\n" + " ".join(str(_pn0["detail"]).split())[:400]))
# Teams (Teams tab): one chip for all flagged teams, colored by the worst kind, names in the hover tooltip;
# a green chip when the worker is on a Cleared team.
def _team_tip(df):
    return "\n".join(wi_t("chips.team_added", name=r["team_name"], date=_date(r["added_at"])) if not pd.isna(r["added_at"]) else str(r["team_name"]) for _, r in df.iterrows())
if suspicious_teams is not None and len(suspicious_teams):
    _flagged = suspicious_teams[suspicious_teams["kind"] != "cleared"]
    _cleared = suspicious_teams[suspicious_teams["kind"] == "cleared"]
    if len(_flagged):
        _worst = RED if _flagged["kind"].isin(["confirmed", "detector_high"]).any() else YEL
        chips.append(_chip_ranked(wi_t("chips.flagged_teams", n=len(_flagged)), _worst, _team_tip(_flagged)))
    if len(_cleared):
        chips.append(_chip_ranked(wi_t("chips.cleared"), GRN, _team_tip(_cleared)))

chips.sort(key=lambda h: _chip_rank.get(h, 2))      # a stable sort: the order within a color is kept
display(HTML('<div style="font-family:sans-serif;padding:0 2px">%s</div>' % "".join(chips)))
