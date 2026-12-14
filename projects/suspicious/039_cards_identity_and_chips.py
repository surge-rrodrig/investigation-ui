# Cell 39: Cards: identity and chips
# type CODE, cellId 46dd767d-41f8-5852-8fef-2cdb63ecec49

# Cards, part 1: identity strip and chips. Copied from the one-worker app's cells "Case header" and "Case header: chips", as functions
# that take one worker's rows. Change them in the one-worker app; do not edit here.
# sw_chips: the chips for linked accounts, referrals and IP lookups stay off in this app (their arguments are passed as None).
import pandas as pd
from html import escape

def _v(df, col):
    if df is None or len(df) == 0 or col not in df.columns:
        return None
    x = df.iloc[0][col]
    return None if pd.isna(x) else x

def wi_paste_share(paste_signals, evidence, scope):
    """How much of the worker's work carries AI paste marks: (share, n, analyzed). Once the worker is analyzed: the tasks with a paste hit (tier 1 or 2 of the analysis,
    so a paste into a field the worker must write) out of the n tasks with written text in the review window. Before that: the responses with any paste signal out of the
    n responses of the last 6 months (cell "Paste signals"), which also counts pastes into fields where AI is allowed and marks that name no tool."""
    try:
        sc = scope.iloc[0] if scope is not None and len(scope) else None
        if sc is not None and pd.notna(sc['tasks']) and int(sc['tasks']) > 0:
            den = int(sc['tasks_with_text']) if pd.notna(sc['tasks_with_text']) else 0
            hits = 0
            if evidence is not None and len(evidence):
                hits = int(evidence[(evidence['kind'] == 'paste_mark') & (evidence['tier'] <= 2)]['task_id'].nunique())
            return (min(1.0, hits / den) if den else None), float(den), True
    except Exception:
        pass
    r, n = _v(paste_signals, 'paste_ratio'), _v(paste_signals, 'responses_with_key')
    return (None if r is None else float(r)), (None if n is None else float(n)), False

def _ago(ts):
    if ts is None:
        return ""
    d = (pd.Timestamp.now(tz="UTC") - pd.to_datetime(ts, utc=True)).days
    if d < 1: return wi_t("header.ago.today")
    if d < 60: return wi_t("header.ago.days", n=d)
    if d < 730: return wi_t("header.ago.months", n=d // 30)
    return wi_t("header.ago.years", n=d // 365)

def _date(ts):
    return wi_t("header.na") if ts is None else wi_pt(ts).strftime("%Y-%m-%d")

def _chip(text, color, title=None):
    tip = f' title="{escape(title)}"' if title else ""
    cur = "cursor:help;" if title else ""
    return f'<span{tip} style="{cur}background:{color};color:#000;padding:3px 10px;border-radius:12px;font-size:13px;margin-right:6px;display:inline-block">{escape(text)}</span>'

YEL, RED, GREY, GRN = "#facc15", "#f87171", "#d1d5db", "#86efac"
MUTED, FG = "#9ca3af", "#f9fafb"

def sw_header(worker_identity):
    """Identity strip of one worker: name, EUID, status, cohort and country."""
    p = worker_identity
    euid = _v(p, "euid") or wi_t("header.na")
    name = f'{_v(p, "first_name") or ""} {_v(p, "last_name") or ""}'.strip() or wi_t("header.no_name")
    status = str(_v(p, "approval_status") or wi_t("header.status_unknown"))
    status_txt = wi_t("header.status_soft_banned", status=status) if _v(p, "soft_banned") else status
    _approved_at = _v(p, "approved_for_work_at")
    # Approval date lives in the status chip's hover tooltip
    status_tip = wi_t("header.approved", date=_date(_approved_at), ago=_ago(_approved_at)) if _approved_at is not None else wi_t("header.not_approved")
    blocked = _v(p, "site_blocked_at")
    # Blocked: the chip carries when the block happened
    _when_blocked = f"{_date(blocked)} ({_ago(blocked)})" if blocked is not None else ""
    chip_txt = (f"{status_txt} {_when_blocked}" if status == "blocked" else wi_t("header.status_blocked", status=status_txt, date=_date(blocked), ago=_ago(blocked))) if blocked is not None else status_txt
    status_color = RED if (status == "blocked" or blocked is not None) else GRN

    def _field(label, value, sub="", red=False):
        c = "#f87171" if red else FG
        s = f'<div style="font-size:12px;color:{MUTED}">{escape(sub)}</div>' if sub else ""
        return f'<div style="min-width:150px"><div style="font-size:12px;color:{MUTED}">{label}</div><div style="color:{c};font-weight:600">{escape(str(value))}</div>{s}</div>'

    def _country_inline():
        # Reference = ID-check country (verified document); fall back to signup when there is no ID check.
        # Sources that differ from the reference are appended in yellow; the source note is a hover tooltip.
        idc, suc, sic = _v(p, "idv_country"), _v(p, "signup_country"), _v(p, "last_signin_country")
        ref = idc or suc
        diffs = [txt for txt, v in ((wi_t("header.country.signup_differs", country=escape(str(suc))), suc), (wi_t("header.country.signin_differs", country=escape(str(sic))), sic)) if v and ref and v != ref]
        val = escape(str(ref or wi_t("header.na"))) + "".join(
            f' <span style="color:{YEL}">· {txt}</span>' for txt in diffs)
        note = (wi_t("header.country.id_verified") if idc else wi_t("header.country.signup_only")) if diffs or not idc else wi_t("header.country.all_match")
        return (f'<span title="{escape(note)}" style="cursor:help;white-space:nowrap">'
                f'<span style="font-size:12px;color:{MUTED};margin-right:4px">{wi_t("header.country")}</span>{val}</span>')

    def _cohort_inline():
        grp, sub = _v(p, "cohort_group"), _v(p, "cohort")
        main = escape(str(grp or sub or wi_t("header.na")))
        extra = f' <span style="color:{MUTED};font-weight:400">· {escape(str(sub))}</span>' if grp and sub and sub != grp else ""
        return (f'<span style="white-space:nowrap"><span style="font-size:12px;color:{MUTED};margin-right:4px">{wi_t("header.cohort")}</span>'
                f'{main}{extra}</span>')


    html = f'''
    <div style="font-family:sans-serif;background:#1f2937;border:1px solid #374151;border-radius:8px;padding:16px 20px;color:{FG}">
      <div style="display:flex;flex-wrap:wrap;align-items:baseline;column-gap:18px;row-gap:4px">
        <span style="font-size:22px;font-weight:700;color:{FG}">{escape(name)}</span>
        <a href="https://app.surgehq.ai/surgers/{escape(euid)}" target="_blank" style="font-size:15px;color:#93c5fd;text-decoration:underline">{escape(euid)}</a>
        <span>{_chip(chip_txt, status_color, status_tip)}</span>
        <span style="font-size:14px;font-weight:600;color:{FG}">{_cohort_inline()}</span>
        <span style="font-size:14px;font-weight:600;color:{FG}">{_country_inline()}</span>
      </div>
    </div>'''
    return html


def sw_chips(untrusted_input, case_summary, paste_signals, ai_scores, platform_flags, ai_agent_inputs, linked_accounts, referrals, worker_ips, admin_actions, suspicious_teams, wi_verdict_evidence, wi_verdict_scope):
    """The chips of one worker, red first."""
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
    return '<div style="font-family:sans-serif;padding:0 2px">%s</div>' % "".join(chips)
