-- Cell 33: Datadog: worker
-- type SQL, cellId d7377899-a901-5faa-a566-546974f73b16
-- output sw_dd_worker

-- Datadog session data per worker on the page (the one-worker app's "Datadog: worker", for a list of workers): one row per worker (counts, pooled replay-test results, flags),
-- or none when Datadog has not been read for the worker yet. Read by the evidence summary, which names the strongest replay-test results.
select upper(euid) as "euid", status as "status", note as "note", views as "views", task_views as "task_views", pastes as "pastes", replay_candidates as "replay_candidates",
       replay_read as "replay_read", pooled as "pooled", flags as "flags", fetched_at as "fetched_at",
       object_construct(*):NOTES::varchar as "notes"
from HEX_DATA.__WORKER_INVESTIGATION.dd_worker
where upper(euid) in ({{ sw_euids | array }})
  and {{ sw_version }} <> ''      -- the pipeline's stamp: read again only after a pipeline run has written (see "Data version")
