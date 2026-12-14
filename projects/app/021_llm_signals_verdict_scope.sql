-- Cell 21: LLM signals: verdict scope
-- type SQL, cellId 5e935847-9e12-5319-bf72-4f4d8ab0c2e1
-- output wi_verdict_scope

-- LLM signals: scope counts for the selected worker, read by the verdict card.
select (select count(*) from HEX_DATA.__WORKER_INVESTIGATION.resp_scope where upper(euid) = upper({{ worker_euid }})) as "tasks",
       (select count(distinct project_id) from HEX_DATA.__WORKER_INVESTIGATION.resp_scope where upper(euid) = upper({{ worker_euid }})) as "projects",
       (select count(*) from HEX_DATA.__WORKER_INVESTIGATION.set_aside where upper(euid) = upper({{ worker_euid }})) as "set_aside_rows",
       (select min(window_start) from HEX_DATA.__WORKER_INVESTIGATION.workers_analysed where upper(euid) = upper({{ worker_euid }})) as "window_start",
       (select max(window_end) from HEX_DATA.__WORKER_INVESTIGATION.workers_analysed where upper(euid) = upper({{ worker_euid }})) as "window_end",
       (select max(last_run_at) from HEX_DATA.__WORKER_INVESTIGATION.workers_analysed where upper(euid) = upper({{ worker_euid }})) as "last_run_at",
       (select count(distinct r.task_id) from HEX_DATA.__WORKER_INVESTIGATION.resp_scope r join HEX_DATA.__WORKER_INVESTIGATION.root_field_text f on f.task_response_id = r.task_response_id
          where upper(r.euid) = upper({{ worker_euid }}) and f.root_len > 0) as "tasks_with_text",
       (select count(distinct r.task_id) from HEX_DATA.__WORKER_INVESTIGATION.resp_scope r join HEX_DATA.__WORKER_INVESTIGATION.review_events v on v.task_response_id = r.task_response_id
          where upper(r.euid) = upper({{ worker_euid }})
            and ((v.source = 'task_response_version' and v.reviewed and coalesce(v.review_score, v.review_score_for_current) is not null and coalesce(v.comment_text, '') not ilike 'Auto-QC%')
                 or (v.source = 'work_review' and v.review_kind in (2, 5, 9)))) as "tasks_reviewed",
       (select count(*) from HEX_DATA.__WORKER_INVESTIGATION.resp_scope where upper(euid) = upper({{ worker_euid }}) and log_events >= {{ WIS_LOG_EVENTS_LIMIT }}) as "log_limit_hits",
       (select count(*) from HEX_DATA.__WORKER_INVESTIGATION.time_units where upper(euid) = upper({{ worker_euid }}) and not coalesce(admin_entered, false)) as "time_reports",
       -- projects where AI use could not be checked (callback shells, or no field rules): JSON list of {p: project name, n: responses, note, k: the note's catalog key, a: its values}
       -- (k and a through object_construct(*), so this runs on a PROJECT_SHAPE view created before the pipeline had them)
       (select to_json(array_agg(object_construct('p', project_name, 'n', responses, 'note', ai_use_note, 'k', o_:AI_USE_NOTE_KEY, 'a', o_:AI_USE_NOTE_ARGS)) within group (order by responses desc))
          from (select *, object_construct(*) as o_ from HEX_DATA.__WORKER_INVESTIGATION.project_shape where upper(euid) = upper({{ worker_euid }}) and ai_use_note is not null)) as "unchecked"
from (select 1 as one) where {{ wi_version }} <> ''
  -- no row while the worker's request is running and no evidence is saved for them yet (2026-12-10): the card then shows nothing, not "no hard evidence"
  and not ({{ wi_version }} like '%analysis running' and not exists (select 1 from HEX_DATA.__WORKER_INVESTIGATION.evidence_t where upper(euid) = upper({{ worker_euid }})))
        -- the pipeline's stamp: read again only after a pipeline run has written (see "LLM signals: data version")
