# Cell 11: LLM signals: refresh tick
# type CODE, cellId 5d0f6f0a-7c1e-4b52-9a61-3e2a1c9b7d02

# One button in the request row (Ruben, 2026-12-09; the separate "Refresh" button is gone). The published app opens on its saved results, so the request status and the
# analysis can be older than the pipeline's last run. This cell runs when "Request analysis" is pressed and sets a new number. Only the request status and the pipeline's
# stamp name it, so a press re-reads those two; the analysis cells follow because they name the stamp (wi_version). The worker's other queries are not touched.
# The button's input cell sits above this one for that reason.
import time as _rt_time
wi_refresh_tick = int(_rt_time.time()) if wi_request_button in (True, False) else 0
