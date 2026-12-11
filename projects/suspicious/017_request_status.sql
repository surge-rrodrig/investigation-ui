-- Cell 17: Request status
-- type SQL, cellId 0f8c3e22-4dcc-5f6c-a172-2e2ad8d949cc
-- output sw_status_q

-- Every listed worker's latest request and what the pipeline has covered for them. Always a fresh read (it names sw_tick).
with r as (
  select coalesce(euid, upper(trim(worker))) as k, status, requested_at, started_at, finished_at, note, error, window_start, window_end
  from HEX_DATA.__WORKER_INVESTIGATION.requests
  where coalesce(euid, upper(trim(worker))) in ({{ sw_all_euids | array }})
  qualify row_number() over (partition by coalesce(euid, upper(trim(worker))) order by requested_at desc) = 1
),
c as (
  select euid, covered_from_date, covered_to_date, analyzed_at, tasks_in_scope
  from HEX_DATA.__WORKER_INVESTIGATION.coverage
  where euid in ({{ sw_all_euids | array }})
  qualify row_number() over (partition by euid order by analyzed_at desc) = 1
)
select coalesce(r.k, c.euid) as "euid", r.status as "req_status", r.requested_at as "requested_at", r.started_at as "started_at", r.finished_at as "finished_at",
       r.note as "note", r.error as "error", r.window_start as "window_start", r.window_end as "window_end",
       c.covered_from_date as "covered_from_date", c.covered_to_date as "covered_to_date", c.analyzed_at as "analyzed_at", c.tasks_in_scope as "tasks_in_scope"
from r full outer join c on c.euid = r.k
where {{ sw_tick }} >= 0
