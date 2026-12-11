<!-- Cell 38: Section: datadog | type MARKDOWN, cellId 8d1f0a52-6c3b-4f7e-9a21-5b0e7c4d1a01 -->

## Datadog session data
For each worker of the run, and a few analysed workers still without Datadog rows (backfill, idle runs included): page views and paste actions from Datadog's RUM events search (`DD_VIEWS`, `DD_PASTES`), and the investigation skill's replay tests on up to `DD_REPLAY_MAX_VIEWS` recordings of task pages (`DD_REPLAY`, with pooled results and flags in `DD_WORKER`). No model call. Needs the project secret `DATADOG_TOKEN` (scopes `rum_apps_read` and `rum_session_replay_read`); it is never printed or stored. The cells run after the request queue is finished and never fail the run; `DD_RUN_LOG` has one row per run.
