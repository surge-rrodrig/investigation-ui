# Cell 73: Work intensity
# type CODE, cellId cab9b6b0-7dba-4dce-a86f-5982642ae4cd

import pandas as pd

def _intensity(spans, range_start, window_h=48, rest_h=6):
    """Peak hours worked in any rolling 48h window (same hourly grid as the No-Sleep chart) and the
    longest stretch with no rest gap of rest_h+ hours, from the CLAIMED timeline (worker-local time)."""
    if spans is None or len(spans) == 0:
        return None
    s = spans[["START", "END"]].copy()
    for c in ("START", "END"):
        if s[c].dt.tz is not None:
            s[c] = s[c].dt.tz_localize(None)
    rs = pd.Timestamp(range_start).normalize()
    s = s[s["END"] > rs]
    s["START"] = s["START"].clip(lower=rs)
    if s.empty:
        return None
    merged = []
    for a, b in s.sort_values("START")[["START", "END"]].itertuples(index=False):
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    W = pd.Timedelta(hours=window_h)
    t0, t1 = merged[0][0], merged[-1][1]
    pts = pd.date_range(t0 + W, t1, freq="1h")
    short = len(pts) == 0
    if short:
        pts = pd.DatetimeIndex([t1])
    best_h, best_t = -1.0, None
    for t in pts:
        w0 = t - W
        h = sum(max(0.0, (min(b, t) - max(a, w0)).total_seconds()) for a, b in merged) / 3600
        if h > best_h:
            best_h, best_t = h, t
    G = pd.Timedelta(hours=rest_h)
    runs, cur = [], [merged[0][0], merged[0][1], merged[0][1] - merged[0][0]]
    for a, b in merged[1:]:
        if a - cur[1] >= G:
            runs.append(cur)
            cur = [a, b, b - a]
        else:
            cur[1] = b
            cur[2] += b - a
    runs.append(cur)
    lo = max(runs, key=lambda r: r[1] - r[0])
    return {
        "peak_hours": best_h, "peak_start": best_t - W, "peak_end": best_t, "peak_partial": short,
        "stretch_hours": (lo[1] - lo[0]).total_seconds() / 3600, "stretch_worked": lo[2].total_seconds() / 3600,
        "stretch_start": lo[0], "stretch_end": lo[1], "rest_h": rest_h,
    }

# Feeds the Activity card. Window = Timeline date range; source = claimed time aligned to submissions.
work_intensity = _intensity(claimed_active_df, date_range_start)
