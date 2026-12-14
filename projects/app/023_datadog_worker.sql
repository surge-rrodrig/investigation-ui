-- Cell 23: Datadog: worker
-- type SQL, cellId 7a3e1c90-2b4d-4e6f-8a1b-0c9d8e7f6a01
-- output wi_dd_worker

-- Datadog session data for the selected worker: one row (counts, pooled replay-test results, flags), or none when Datadog has not been read for this worker yet.
-- Written by the private pipeline (cell "Datadog: session data and replay tests").
select status as "status", note as "note", views as "views", task_views as "task_views", pastes as "pastes", replay_candidates as "replay_candidates", replay_read as "replay_read",
       pooled as "pooled", flags as "flags", fetched_at as "fetched_at",
       object_construct(*):NOTES::varchar as "notes",      -- the note as JSON [{key, args}] (wording step 3); NULL before the pipeline wrote it
       (select count(*) from HEX_DATA.__WORKER_INVESTIGATION.dd_pastes p where upper(p.euid) = upper({{ worker_euid }}) and p.length > {{ WIS_DD_LONG_PASTE_CHARS }}) as "long_pastes",
       (select max(p.length) from HEX_DATA.__WORKER_INVESTIGATION.dd_pastes p where upper(p.euid) = upper({{ worker_euid }})) as "longest_paste"
from HEX_DATA.__WORKER_INVESTIGATION.dd_worker
where upper(euid) = upper({{ worker_euid }})
  and {{ wi_version }} <> ''      -- the pipeline's stamp: read again only after a pipeline run has written (see "LLM signals: data version")
