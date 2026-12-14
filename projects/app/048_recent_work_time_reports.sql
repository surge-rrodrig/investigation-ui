-- Cell 48: Recent work: time reports
-- type SQL, cellId aece45ad-352b-471e-a70b-a36ec893a490
-- output recent_time

-- Recent work tab: the selected worker's own time reports of the last 30 days, summed per project and per day. Read by "Recent work list".
-- A time report has no work date, only the time it was filed, so the day is the filing day (Pacific time). Reports entered by an admin are left out.
select to_date(convert_timezone('UTC', 'America/Los_Angeles', e.created_at)) as "day", e.project_id as "project_id", p.name as "project_name",
       sum(e.time_in_minutes)::float as "minutes", count(*) as "reports"
from FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.USERS u
join FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TIMED_WORK_ENTRIES e
  on e.user_id = u.id and e.deleted_at is null and not coalesce(e._fivetran_deleted, false) and coalesce(e.time_in_minutes, 0) > 0
 and e.admin_created_by_user_id is null
 and convert_timezone('UTC', 'America/Los_Angeles', e.created_at) >= dateadd('day', -({{ WIS_RECENT_WORK_DAYS }} - 1), to_date(convert_timezone('UTC', 'America/Los_Angeles', sysdate())))
left join FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.PROJECTS p on p.id = e.project_id
where {{ worker_euid }} <> '' and upper(u.euid) = upper({{ worker_euid }})
group by 1, 2, 3
