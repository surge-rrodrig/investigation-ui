<!-- Cell 36: Section: request queue | type MARKDOWN, cellId cd46edda-32ff-488b-99d1-27369b6490e4 | app tab: Tab 1 -->

## Request queue
Requests come from the app as rows in `REQUESTS` (worker, who asked, window as absolute UTC dates, status `pending` / `running` / `done` / `failed`). The *Settings* cell claims the pending ones at the start of a run (one window per run); the cell below marks them done and rebuilds the `COVERAGE` view (per worker: the dates the last analysis covers and when it ran). A run replaces a worker's window; it does not extend it. Inference is on for requested runs unless today's estimated spend has reached `DAILY_SPEND_CAP_USD`. With no pending request the run is idle and every cell is skipped.
