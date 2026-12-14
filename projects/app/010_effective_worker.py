# Cell 10: Effective worker
# type CODE, cellId af2332d6-8ddb-47bf-bb16-91619c9b76dd

# Override wins when filled in; otherwise the position in the worker list. All queries read worker_id.
# A session starts at the top of the list. Choosing a worker in "Jump to a worker" moves the position there, and the "Previous" / "Next worker" buttons move it one step.
# Hex cannot set an input from code, so the jump box keeps its last choice after a step; the navigation line shows the worker actually on screen.
_ew_list = [str(x) for x in top_workers['euid'].tolist()] if top_workers is not None and len(top_workers) else []
_ew_pick = str(worker_pick or '').strip()
if nav_state.get('i') is None or nav_state.get('pick') != _ew_pick:
    if _ew_pick in _ew_list:
        nav_state['i'] = _ew_list.index(_ew_pick)
    elif nav_state.get('i') is None and _ew_list:
        nav_state['i'] = 0
    nav_state['pick'] = _ew_pick
# A step is applied after the position is set, not instead of it (2026-12-09): the first press of a new session starts the app's kernel, so the position is set in the
# same run as the press, and the press used to be lost (the reviewer stayed on "1 of 50").
if not (worker_override or '').strip() and nav_state.get('i') is not None:
    if nav_next_btn and nav_state['i'] + 1 < len(_ew_list):
        nav_state['i'] += 1
    elif nav_prev_btn and nav_state['i'] > 0:
        nav_state['i'] -= 1
nav_index, nav_total = nav_state.get('i'), len(_ew_list)
worker_id = (worker_override or '').strip() or (_ew_list[nav_index] if nav_index is not None else _ew_pick)
# Fresh reads (moved here on 2026-12-08 from a cell of its own; every code cell costs about a second around it). Hex serves a SQL cell from its result cache when the
# same query ran in the last 60 minutes. wi_fresh (the time of this app run) makes a query's text differ on every run; only the request status and the pipeline's
# stamp ("LLM signals: data version") name it. The queries on the pipeline's tables name the stamp (wi_version), so they read again only after a pipeline run.
import time as _ew_time
wi_fresh = int(_ew_time.time())

# Display time zone (Ruben, 2026-12-08): every time the app shows is Pacific time, labeled PT. The warehouse holds UTC. The Timeline tab is the exception: worker-local time.
import pandas as _wi_pd
WI_TZ = 'America/Los_Angeles'

def wi_pt(x):
    """A UTC time from the warehouse (naive means UTC) as a naive Pacific-time Timestamp; None and NaT pass through."""
    t = _wi_pd.to_datetime(x)
    if t is None or t is _wi_pd.NaT:
        return t
    return (t.tz_localize('UTC') if t.tzinfo is None else t).tz_convert(WI_TZ).tz_localize(None)
