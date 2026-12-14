-- Cell 31: Recent work: time reports
-- type SQL, cellId eb078aa5-ac61-52df-960b-bdf9d68ea620
-- output sw_recent_time

-- Time reports per worker on the page (the one-worker app's "Recent work: time reports", grouped by worker): the workers' own time reports of the last 30 days, summed per
-- project and per day. A time report has no work date, only the time it was filed, so the day is the filing day (Pacific time). Reports entered by an admin are left out.
select e.user_id as "user_id", to_date(convert_timezone('UTC', 'America/Los_Angeles', e.created_at)) as "day", e.project_id as "project_id", p.name as "project_name",
       sum(e.time_in_minutes)::float as "minutes", count(*) as "reports"
from FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TIMED_WORK_ENTRIES e
left join FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.PROJECTS p on p.id = e.project_id
where e.user_id in ({{ sw_user_ids | array }}) and e.deleted_at is null and not coalesce(e._fivetran_deleted, false) and coalesce(e.time_in_minutes, 0) > 0
  and e.admin_created_by_user_id is null
  and convert_timezone('UTC', 'America/Los_Angeles', e.created_at) >= dateadd('day', -({{ WIS_RECENT_WORK_DAYS }} - 1), to_date(convert_timezone('UTC', 'America/Los_Angeles', sysdate())))
group by 1, 2, 3, 4
