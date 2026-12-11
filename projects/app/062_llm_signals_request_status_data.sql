-- Cell 62: LLM signals: request status data
-- type SQL, cellId e7028605-4a77-4e80-82b8-73bc92bc3774
-- output wi_request_status

-- Request queue, app side: the selected worker's latest request and what the pipeline has covered for them. Read by "LLM signals: request status".
select r.status as "req_status", r.requested_at as "requested_at", r.started_at as "started_at", r.finished_at as "finished_at", r.note as "note", r.error as "error",
       r.window_start as "window_start", r.window_end as "window_end", r.dispatched_at as "dispatched_at",
       c.covered_from_date as "covered_from_date", c.covered_to_date as "covered_to_date", c.last_day_partial as "last_day_partial", c.analyzed_at as "analyzed_at", c.tasks_in_scope as "tasks_in_scope",
       sysdate() as "now_utc"
from (select 1 as one where {{ wi_request_tick }} >= 0 and {{ wi_fresh }} >= 0 and {{ wi_refresh_tick }} >= 0) x      -- naming wi_request_tick makes this query run after the insert cell; both values change on every run, so the result cache is never used
left join (select * from HEX_DATA.__WORKER_INVESTIGATION.requests
           where {{ worker_euid }} <> '' and (upper(worker) = upper({{ worker_euid }}) or upper(euid) = upper({{ worker_euid }}))
           qualify row_number() over (order by requested_at desc) = 1) r on true
left join (select * from HEX_DATA.__WORKER_INVESTIGATION.coverage where {{ worker_euid }} <> '' and upper(euid) = upper({{ worker_euid }})
           qualify row_number() over (order by analyzed_at desc) = 1) c on true
