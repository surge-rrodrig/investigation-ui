# Cell 15: LLM signals: data version key
# type CODE, cellId 5d0f6f0a-7c1e-4b52-9a61-3e2a1c9b7d03

# wi_version: the pipeline's stamp as text; when it could not be read, the time of this run, so the queries read fresh. In a cell of its own (2026-12-08) so that
# a press of "Request analysis" reruns only the cells that read the pipeline's tables, not every cell that reads the worker ids.
try:
    _dv = wi_version_q.iloc[0]['v'] if wi_version_q is not None and len(wi_version_q) else None
except Exception:
    _dv = None
# While the worker's latest request is running the value ends in 'analysis running' (2026-12-10): the scope query then returns no row until the run has saved evidence.
try:
    _dv_busy = bool(int(wi_version_q.iloc[0]['busy'] or 0))
except Exception:
    _dv_busy = False
wi_version = ('pipeline %s%s' % (_dv, ' analysis running' if _dv_busy else '')) if _dv is not None and str(_dv) not in ('', 'None', 'nan', 'NaT', '<NA>') else 'app run %d' % max(wi_fresh, wi_refresh_tick)
