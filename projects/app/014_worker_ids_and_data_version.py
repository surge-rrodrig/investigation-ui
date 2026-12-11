# Cell 14: Worker ids and data version
# type CODE, cellId aa180b1c-5456-4896-9c6e-5dff2d1f07af

# worker_user_id and worker_euid from "Worker ids". (wi_version is set in "LLM signals: data version key".)
# worker_user_id: the user id as text; the typed text when the lookup returned nothing. worker_euid: '' when the worker was not found.
# wi_version: the pipeline's stamp as text; when it could not be read, the time of this app run, so the queries read fresh.
def _wk_val(df, col):
    try:
        v = df.iloc[0][col] if df is not None and len(df) else None
        return None if v is None or str(v) in ('', 'None', 'nan', 'NaT', '<NA>') else str(v)
    except Exception:
        return None
worker_user_id = _wk_val(wi_worker_ids, 'user_id') or str(worker_id or '').strip()
worker_euid = _wk_val(wi_worker_ids, 'euid') or ''

