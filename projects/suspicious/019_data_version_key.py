# Cell 19: Data version key
# type CODE, cellId 34017635-0f1c-58c9-a02a-d5ed6cb35e1d

# sw_version: the pipeline's stamp as text; when it could not be read, the time of this run, so the queries read fresh.
try:
    _sw_dv = sw_version_q.iloc[0]['v'] if sw_version_q is not None and len(sw_version_q) else None
except Exception:
    _sw_dv = None
sw_version = ('pipeline %s' % _sw_dv) if _sw_dv is not None and str(_sw_dv) not in ('', 'None', 'nan', 'NaT', '<NA>') else 'app run %d' % sw_tick
