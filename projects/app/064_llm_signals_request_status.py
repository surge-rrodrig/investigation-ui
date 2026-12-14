# Cell 64: LLM signals: request status
# type CODE, cellId 6045c63b-f0b8-4109-a5eb-774b42355c61
# app tab: Overview

# Request queue, app side: one muted status line for the selected worker (what is covered, what is waiting, when the next scheduled run starts). Clock times are shown in Pacific time and say so; windows and coverage are UTC dates.
import pandas as pd
from html import escape
from IPython.display import HTML, display

# Minutes past each hour at which the private pipeline's schedules start (set up in the Hex UI on 2026-12-03). Change this when the schedules change.
WI_SCHEDULE_MINUTES = tuple(WIS_SCHEDULE_MINUTES)
WI_RUN_MINUTES = WIS_RUN_MINUTES      # about how long a requested run takes
WI_DISPATCH_MINUTES = WIS_DISPATCH_MINUTES  # about how long a request takes when the app starts the run itself (one worker: 6 to 14 minutes, measured 2026-12-09)
WI_DISPATCH_GRACE = WIS_DISPATCH_GRACE_MINUTES     # minutes after which a started run that has not taken the request is given up on: the ETA goes back to the schedule
WI_SCHEDULE_LAG = WIS_SCHEDULE_LAG_MINUTES      # minutes after its slot by which a scheduled run has started (observed: 2 to 4)

def _wi_rs_v(r, k):
    x = r.get(k) if r is not None else None
    return None if x is None or (not isinstance(x, (list, dict)) and pd.isna(x)) else x

def _wi_rs_ts(x):
    """Any date or timestamp as a timezone-naive UTC Timestamp (Hex may hand back timezone-aware values)."""
    t = pd.Timestamp(x)
    return t.tz_convert('UTC').tz_localize(None) if t.tzinfo is not None else t

def _wi_rs_clock(t):
    """A naive UTC time as a Pacific clock time."""
    t = wi_pt(t)
    return wi_t('request.clock.am' if t.hour < 12 else 'request.clock.pm', h=(t.hour % 12) or 12, m=t.minute)

def _wi_rs_day(d):
    d = _wi_rs_ts(d)
    return '%s %d' % (d.strftime('%b'), d.day)

def _wi_rs_rel(t, now, about=False):
    """A time relative to now, in plain words (Ruben, 2026-12-03: a UTC clock time means little to most viewers). Falls back to the Pacific date and time beyond a day."""
    t = _wi_rs_ts(t)
    m = int(round((t - now).total_seconds() / 60.0))
    if abs(m) >= 24 * 60:
        if wi_pt(t).date() != wi_pt(now).date():
            return wi_t('request.rel.on_day', day=_wi_rs_day(wi_pt(t)), clock=_wi_rs_clock(t))
        return wi_t('request.rel.at_clock', clock=_wi_rs_clock(t))
    n = abs(m)
    if m == 0 or (m < 0 and about):
        return wi_t('request.rel.any_minute') if about else wi_t('request.rel.just_now')
    h = int(round(n / 60.0))      # whole hours, used from 90 minutes on
    if m > 0:
        return wi_t('request.rel.in.minutes', n=n, about=about) if n < 90 else wi_t('request.rel.in.hours', h=h, about=about)
    return wi_t('request.rel.ago.minutes', n=n) if n < 90 else wi_t('request.rel.ago.hours', h=h)

def _wi_rs_eta(t, now):
    """'ETA ~12 minutes' until t (Ruben, 2026-12-03: one short form everywhere); 'ETA any minute' once t has passed."""
    m = int(round((_wi_rs_ts(t) - now).total_seconds() / 60.0))
    return wi_t('request.eta.now') if m < 1 else wi_t('request.eta', m=m)

def _wi_rs_next_run(now):
    for h in range(0, 3):
        for m in sorted(WI_SCHEDULE_MINUTES):
            t = now.replace(minute=0, second=0, microsecond=0) + pd.Timedelta(hours=h, minutes=m)
            if t > now:
                return t

def _wi_rs_req_run(requested_at, now):
    """The scheduled run a queued request is waiting for: the first slot after it was made. A scheduled run starts a few minutes after its slot, so the request stays tied to that
    slot until WI_SCHEDULE_LAG minutes past it (Ruben, 2026-12-03: the ETA jumped from 18 to 44 minutes when the clock passed the slot before the run had started); after that, the next slot."""
    slot = _wi_rs_next_run(_wi_rs_ts(requested_at))
    return slot if now <= slot + pd.Timedelta(minutes=WI_SCHEDULE_LAG) else _wi_rs_next_run(now)

def _wi_rs_ready(r, now):
    """When a waiting or running request should be done. A run the app started (dispatched_at) needs no scheduled slot."""
    disp = _wi_rs_v(r, 'dispatched_at')
    if _wi_rs_v(r, 'req_status') == 'running':
        return _wi_rs_ts(_wi_rs_v(r, 'started_at') or now) + pd.Timedelta(minutes=WI_DISPATCH_MINUTES if disp is not None else WI_RUN_MINUTES)
    if disp is not None and now <= _wi_rs_ts(disp) + pd.Timedelta(minutes=WI_DISPATCH_GRACE):
        return _wi_rs_ts(disp) + pd.Timedelta(minutes=WI_DISPATCH_MINUTES)
    return _wi_rs_req_run(r['requested_at'], now) + pd.Timedelta(minutes=WI_RUN_MINUTES)

def _wi_rs_work(days):
    """Completed tasks in the last `days` days for the selected worker (SQL cell "LLM signals: work in window"); None when unknown."""
    try:
        v = wi_work_window.iloc[0]['n%d' % days]
        return None if pd.isna(v) else int(v)
    except Exception:
        return None

def _wi_rs_nowork(days, now):
    """A sentence when the chosen window holds no completed work (nothing to queue), with the nearest longer window that has some; '' otherwise."""
    if _wi_rs_work(days) != 0:
        return ''
    out = wi_t('request.nowork', days=days)
    for d in (60, 90, 120):
        m = _wi_rs_work(d)
        if d > days and m:
            return out + ' ' + wi_t('request.nowork.longer', days=d, n=m)
    try:
        last = wi_work_window.iloc[0]['last_completed_at']
        last = None if pd.isna(last) else wi_pt(_wi_rs_ts(last))
    except Exception:
        last = None
    if last is None:
        return out + ' ' + wi_t('request.nowork.none_on_record')
    return out + ' ' + wi_t('request.nowork.last', day=_wi_rs_day(last), year=None if last.year == now.year else last.year)

def wi_request_status_text(r, days, euid, msg=''):
    now = _wi_rs_ts(_wi_rs_v(r, 'now_utc') or pd.Timestamp.now(tz='UTC'))
    parts = [msg] if msg else []
    if not euid:
        return ' '.join(parts + [wi_t('request.status.no_worker')])
    status = _wi_rs_v(r, 'req_status')
    nxt = _wi_rs_next_run(now)
    span = {}      # the request's window, when it has one: start and end for the templates that name it
    if _wi_rs_v(r, 'window_start') is not None and _wi_rs_v(r, 'window_end') is not None:
        span = {'start': _wi_rs_day(r['window_start']), 'end': _wi_rs_day(r['window_end'])}
    if status == 'pending':
        parts.append(wi_t('request.status.queued', when=_wi_rs_rel(r['requested_at'], now),
                          eta=_wi_rs_eta(_wi_rs_ready(r, now), now), **span))
    elif status == 'running':
        st = _wi_rs_ts(_wi_rs_v(r, 'started_at') or now)
        parts.append(wi_t('request.status.running', when=_wi_rs_rel(st, now), eta=_wi_rs_eta(_wi_rs_ready(r, now), now), **span))
    elif status == 'failed':
        _req = _wi_rs_ts(r['requested_at'])
        _err = str(_wi_rs_v(r, 'error') or wi_t('request.status.no_reason')).rstrip('.')
        _today = wi_pt(_req).date() == wi_pt(now).date()      # today: the clock time alone
        parts.append(wi_t('request.status.failed', day=None if _today else _wi_rs_day(wi_pt(_req)), clock=_wi_rs_clock(_req), error=_err))
    cf, ct = _wi_rs_v(r, 'covered_from_date'), _wi_rs_v(r, 'covered_to_date')
    if status == 'running':
        pass      # the worker's tables are being rebuilt right now, so nothing is said about coverage until the run ends
    elif cf is not None and ct is not None:
        cf, ct = _wi_rs_ts(cf).normalize(), _wi_rs_ts(ct).normalize()
        an = _wi_rs_v(r, 'analyzed_at')
        if _wi_rs_v(r, 'tasks_in_scope') is not None and int(_wi_rs_v(r, 'tasks_in_scope')) == 0:      # an analysis that found no work in its window
            parts.append(wi_t('request.status.nothing', start=_wi_rs_day(cf), end=_wi_rs_day(ct), when=_wi_rs_rel(an, now) if an is not None else None))
        else:
            parts.append(wi_t('request.status.covers', pending=status == 'pending', start=_wi_rs_day(cf), end=_wi_rs_day(ct), when=_wi_rs_rel(an, now) if an is not None else None))
        # coverage by actual dates: the selected window, ending today, against the covered span
        w_to = now.normalize()
        w_from = w_to - pd.Timedelta(days=days - 1)
        older = max(0, (min(cf, w_to + pd.Timedelta(days=1)) - w_from).days)
        newer = max(0, (w_to - max(ct, w_from - pd.Timedelta(days=1))).days)
        partial = bool(_wi_rs_v(r, 'last_day_partial')) and w_from <= ct <= w_to
        newer_n = newer + (1 if partial else 0)      # days of newer work, counting a partly covered last day
        if older and newer:
            parts.append(wi_t('request.gap.both', days=days, older=older, newer=newer_n))
        elif older:
            parts.append(wi_t('request.gap.earlier', days=days, n=older))
        elif newer:
            parts.append(wi_t('request.gap.newer', days=days, n=newer_n))
        elif partial:
            parts.append(wi_t('request.gap.partial'))
        if status == 'done' and 'inference' in str(_wi_rs_v(r, 'note') or '').lower():
            parts.append(wi_t('request.status.note', note=str(r['note']).rstrip('.')))
    elif status not in ('pending', 'running') and not _wi_rs_nowork(days, now):
        parts.append(wi_t('request.status.not_analyzed'))
    if status not in ('pending', 'running') and _wi_rs_nowork(days, now):
        parts.append(_wi_rs_nowork(days, now))
    return ' '.join(parts)

_wi_rs_row = wi_request_status.iloc[0].to_dict() if wi_request_status is not None and len(wi_request_status) else None
# One card (Ruben, 2026-12-03), exactly as tall as the review-window and request-button controls beside it, so the row lines up top and bottom.
# It holds a one-line headline and, in small type under it, when the status was read (the published app opens on saved results); the full sentence goes in the cell "LLM signals: request detail" in the row below.
def wi_request_headline(r, euid):
    """(text, color) for the card."""
    now = _wi_rs_ts(_wi_rs_v(r, 'now_utc') or pd.Timestamp.now(tz='UTC'))
    if not euid:
        return wi_t('request.head.no_worker'), '#fbbf24'
    status = _wi_rs_v(r, 'req_status')
    if status == 'pending':
        return wi_t('request.head.queued', eta=_wi_rs_eta(_wi_rs_ready(r, now), now)), '#f9fafb'
    if status == 'running':
        return wi_t('request.head.running', eta=_wi_rs_eta(_wi_rs_ready(r, now), now)), '#f9fafb'
    if status == 'failed':
        return wi_t('request.head.failed'), '#f87171'
    cf, ct = _wi_rs_v(r, 'covered_from_date'), _wi_rs_v(r, 'covered_to_date')
    if cf is not None and ct is not None:
        if _wi_rs_v(r, 'tasks_in_scope') is not None and int(_wi_rs_v(r, 'tasks_in_scope')) == 0:
            return wi_t('request.head.no_work_span', start=_wi_rs_day(cf), end=_wi_rs_day(ct)), '#f9fafb'
        return wi_t('request.head.covers', start=_wi_rs_day(cf), end=_wi_rs_day(ct)), '#f9fafb'
    if _wi_rs_work(wi_request_days) == 0:
        return wi_t('request.head.no_work_days', days=wi_request_days), '#fbbf24'
    return wi_t('request.head.not_analyzed'), '#fbbf24'


WI_REQ_CARD_HEIGHT = 60      # pixels: the height of a label plus a Hex input, measured in the app
_wi_rs_euid = (worker_euid or '').strip()
_wi_rs_txt = wi_request_status_text(_wi_rs_row, wi_request_days, _wi_rs_euid, wi_request_msg)
_wi_rs_new = _wi_rs_txt.endswith(wi_t('request.status.not_analyzed'))
wi_request_detail = '' if (_wi_rs_new and not wi_request_msg) else _wi_rs_txt
_wi_rs_head, _wi_rs_color = wi_request_headline(_wi_rs_row, _wi_rs_euid)
_wi_rs_now = _wi_rs_ts(_wi_rs_v(_wi_rs_row, 'now_utc') or pd.Timestamp.now(tz='UTC'))
display(HTML('<div style="box-sizing:border-box;height:%dpx;display:flex;flex-direction:column;justify-content:center;background:#1f2937;border:1px solid #374151;border-radius:8px;padding:0 16px;'
             'font-family:sans-serif;white-space:nowrap;overflow:hidden"><div style="font-size:14px;font-weight:600;color:%s">%s</div>'
             '<div style="font-size:11px;color:#9ca3af;margin-top:3px">%s</div></div>'
             % (WI_REQ_CARD_HEIGHT, _wi_rs_color, escape(_wi_rs_head), escape(wi_t('request.as_of', day=_wi_rs_day(wi_pt(_wi_rs_now)), clock=_wi_rs_clock(_wi_rs_now))))))
