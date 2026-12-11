# Cell 17: Case header
# type CODE, cellId 01a22cad-32db-770d-9467-c9382eaa06f4
# app tab: Overview

# Identity strip (2026-12-08): name, EUID, status, cohort and country, from "Worker identity" alone (one small query that runs before the others start), so it is the first thing on the page for a new worker.
# The chips are in "Case header: chips"; the sleep chip is in "Claimed time card".
import pandas as pd
from html import escape
from IPython.display import HTML, display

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
display(HTML(html))
