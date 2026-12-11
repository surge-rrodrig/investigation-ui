-- Cell 24: Datadog: recordings read
-- type SQL, cellId 7a3e1c90-2b4d-4e6f-8a1b-0c9d8e7f6a03
-- output wi_dd_replay

-- Datadog recordings the pipeline read for the selected worker, one row per recording, with the replay-test results and flags.
select r.view_id as "view_id", r.session_id as "session_id", r.task_id as "task_id", r.started_at as "started_at", r.time_spent_s as "time_spent_s", r.status as "status",
       r.result as "result", r.flags as "flags", s.project_name as "project_name"
from HEX_DATA.__WORKER_INVESTIGATION.dd_replay r
left join (select lower(task_id) as task_id, any_value(project_name) as project_name from HEX_DATA.__WORKER_INVESTIGATION.resp_scope where upper(euid) = upper({{ worker_euid }}) group by 1) s on s.task_id = r.task_id
where upper(r.euid) = upper({{ worker_euid }})
  and {{ wi_version }} <> ''      -- the pipeline's stamp: read again only after a pipeline run has written (see "LLM signals: data version")
order by r.started_at
