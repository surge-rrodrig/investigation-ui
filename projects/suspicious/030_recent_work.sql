-- Cell 30: Recent work
-- type SQL, cellId 7fb80b6f-86d1-5c72-a20b-3de346756988
-- output sw_recent_work_q

-- Recent work per worker on the page (the one-worker app's "Recent work", for a list of workers): the worker's own submitted task responses of the last 30 days (Pacific days),
-- newest first, 2000 per worker at most. A row counts as the worker's own when it has time spent, session metadata and a recorded reason for its status, is not a copy and was
-- not submitted or canceled through the API. Statuses 2, 5, 7, 9 with a completion time. hidden = rows of the last 30 days that are not the worker's own; a worker with only
-- such rows gets one row with the response columns empty.
with a as (
  select tr.user_id, tr.id, tr.project_id, tr.completed_at,
         (coalesce(tr.time_spent_in_secs, 0) > 0
          and tr.copied_from_id is null
          and tr.status_change_reason is not null
          and tr.status_change_reason not ilike '%via API%' and tr.status_change_reason not ilike '%external API%'
          and not (tr.metadata is null or to_varchar(tr.metadata) in ('{}', ''))) as is_own
  from FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASK_RESPONSES tr
  where tr.user_id in ({{ sw_user_ids | array }}) and tr.status in (2, 5, 7, 9) and tr.completed_at is not null
    and tr.created_at >= dateadd('day', -{{ WIS_WORK_LOOKBACK_DAYS }}, sysdate())
    and convert_timezone('UTC', 'America/Los_Angeles', tr.completed_at) >= dateadd('day', -({{ WIS_RECENT_WORK_DAYS }} - 1), to_date(convert_timezone('UTC', 'America/Los_Angeles', sysdate())))
),
g as (select user_id, count_if(not is_own) as hidden from a group by 1),
r as (
  select user_id, id, project_id, completed_at from a where is_own
  qualify row_number() over (partition by user_id order by completed_at desc) <= {{ WIS_RECENT_WORK_MAX_ROWS }}
)
select g.user_id as "user_id", g.hidden as "hidden", r.id as "response_id", r.project_id as "project_id", p.name as "project_name", r.completed_at as "submitted_at"
from g
left join r on r.user_id = g.user_id
left join FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.PROJECTS p on p.id = r.project_id
order by g.user_id, r.completed_at desc
