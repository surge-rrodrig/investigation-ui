# Cell 60: LLM signals: window options
# type CODE, cellId caf6a00c-5215-41fe-86a8-cd58e223e7dd

# Options of the "Review window" dropdown (Ruben, 2026-12-03): only the windows in which the selected worker completed work, each with its task count,
# e.g. "Last 30 days (12)". A window with nothing to analyze is not offered, so it cannot be queued. The dropdown returns the plain value ("Last 30 days").
# When the count could not be read, all four windows are offered without a number.
import pandas as pd
def _wi_wo_n(days):
    try:
        v = wi_work_window.iloc[0]['n%d' % days]
        return None if pd.isna(v) else int(v)
    except Exception:
        return None
wi_window_options = pd.DataFrame([{'value': wi_t('window.last_days', n=_d), 'label': wi_t('window.last_days', n=_d, count=_n)}
                                  for _d in WIS_WINDOW_OPTIONS_DAYS for _n in [_wi_wo_n(_d)] if _n is None or _n > 0], columns=['value', 'label'])
