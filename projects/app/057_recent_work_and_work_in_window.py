# Cell 57: Recent work and work in window
# type CODE, cellId 580a8450-a4db-4690-abd7-72174306afbb

# Splits wi_work_base (SQL cell "Recent work") into the two dataframes the page reads, with the columns they had as SQL cells of their own:
# recent_work (response_id, project_id, project_name, submitted_at, hidden) and wi_work_window (one row: n30, n60, n90, n120, last_completed_at).
import pandas as pd
_wb = wi_work_base if wi_work_base is not None else pd.DataFrame()
_WB_RW, _WB_WW = ['response_id', 'project_id', 'project_name', 'submitted_at', 'hidden'], ['n30', 'n60', 'n90', 'n120', 'last_completed_at']
if len(_wb) and all(_c in _wb.columns for _c in _WB_RW + _WB_WW):
    recent_work = _wb[_wb['response_id'].notna()][_WB_RW].reset_index(drop=True)
    wi_work_window = _wb[_WB_WW].head(1).reset_index(drop=True)
else:
    recent_work, wi_work_window = pd.DataFrame(columns=_WB_RW), pd.DataFrame(columns=_WB_WW)
