-- Cell 34: Datadog: recordings read
-- type SQL, cellId a00554b6-cdff-5cc6-beaa-64da0f95712b
-- output sw_dd_replay

-- Datadog recordings the pipeline read, per worker on the page (the one-worker app's "Datadog: recordings read", for a list of workers): one row per recording, with the
-- replay-test results and flags. Read by the evidence summary.
select upper(r.euid) as "euid", r.view_id as "view_id", r.session_id as "session_id", r.task_id as "task_id", r.started_at as "started_at", r.time_spent_s as "time_spent_s", r.status as "status",
       r.result as "result", r.flags as "flags", s.project_name as "project_name"
from HEX_DATA.__WORKER_INVESTIGATION.dd_replay r
left join (select upper(euid) as euid, lower(task_id) as task_id, any_value(project_name) as project_name from HEX_DATA.__WORKER_INVESTIGATION.resp_scope
           where upper(euid) in ({{ sw_euids | array }}) group by 1, 2) s on s.euid = upper(r.euid) and s.task_id = r.task_id
where upper(r.euid) in ({{ sw_euids | array }})
  and {{ sw_version }} <> ''      -- the pipeline's stamp: read again only after a pipeline run has written (see "Data version")
order by 1, r.started_at
