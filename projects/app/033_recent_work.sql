-- Cell 33: Recent work
-- type SQL, cellId 88e52724-766e-46d5-89c3-c07448af2acc
-- output wi_work_base

-- Recent work and work in window, one scan of the worker's task responses (2026-12-08; before, "Recent work" and "LLM signals: work in window" each scanned them).
-- Read by the cell below, which splits the result into recent_work (Recent work tab) and wi_work_window (request queue).
-- A row counts as the worker's own when it has time spent, session metadata and a recorded reason for its status, is not a copy and was not submitted or canceled
-- through the API (Ruben, 2026-12-04: QC and delivery copies and callback projects are noise). Statuses 2, 5, 7, 9 (completed, gold-standard completed,
-- overcompleted, rejected) with a completion time; the status-11 duplicate a review edit leaves behind is left out.
-- Columns on every row: n30 / n60 / n90 / n120 = own tasks completed in the last 30 / 60 / 90 / 120 days (a cheap upper bound of the pipeline's scope; zero here means zero there),
-- last_completed_at, hidden = rows of the last 30 days that are not the worker's own. One row per own response of the last 30 days, newest first, 2000 at most;
-- a worker with none still gets one row, with the response columns empty.
-- Days (Ruben, 2026-12-08): the listed responses and hidden use Pacific days, like the Recent work tab; n30 / n60 / n90 stay on UTC days because the pipeline's windows are UTC dates.
with a as (
  select tr.id, tr.task_id, tr.project_id, tr.completed_at,
         (coalesce(tr.time_spent_in_secs, 0) > 0
          and tr.copied_from_id is null
          and tr.status_change_reason is not null
          and tr.status_change_reason not ilike '%via API%' and tr.status_change_reason not ilike '%external API%'
          and not (tr.metadata is null or to_varchar(tr.metadata) in ('{}', ''))) as is_own
  from FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASK_RESPONSES tr
  where tr.user_id = {{ worker_user_id }} and tr.status in (2, 5, 7, 9) and tr.completed_at is not null
    and tr.created_at >= dateadd('day', -{{ WIS_WORK_LOOKBACK_DAYS }}, sysdate())
),
g as (
  select count(distinct iff(is_own and completed_at >= dateadd('day', -29, to_date(sysdate())), task_id, null)) as n30,
         count(distinct iff(is_own and completed_at >= dateadd('day', -59, to_date(sysdate())), task_id, null)) as n60,
         count(distinct iff(is_own and completed_at >= dateadd('day', -89, to_date(sysdate())), task_id, null)) as n90,
         count(distinct iff(is_own and completed_at >= dateadd('day', -119, to_date(sysdate())), task_id, null)) as n120,
         max(iff(is_own, completed_at, null)) as last_completed_at,
         count_if(not is_own and convert_timezone('UTC', 'America/Los_Angeles', completed_at) >= dateadd('day', -({{ WIS_RECENT_WORK_DAYS }} - 1), to_date(convert_timezone('UTC', 'America/Los_Angeles', sysdate())))) as hidden
  from a
),
r as (
  select id, project_id, completed_at from a
  where is_own and convert_timezone('UTC', 'America/Los_Angeles', completed_at) >= dateadd('day', -({{ WIS_RECENT_WORK_DAYS }} - 1), to_date(convert_timezone('UTC', 'America/Los_Angeles', sysdate())))
  order by completed_at desc limit {{ WIS_RECENT_WORK_MAX_ROWS }}
)
select g.n30 as "n30", g.n60 as "n60", g.n90 as "n90", g.n120 as "n120", g.last_completed_at as "last_completed_at", g.hidden as "hidden",
       r.id as "response_id", r.project_id as "project_id", p.name as "project_name", r.completed_at as "submitted_at"
from g
left join r on true
left join FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.PROJECTS p on p.id = r.project_id
order by r.completed_at desc
