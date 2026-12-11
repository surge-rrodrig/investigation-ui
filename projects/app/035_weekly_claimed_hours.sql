-- Cell 35: Weekly claimed hours
-- type SQL, cellId 01a22cac-0033-7748-b8e7-0f7eb25cfed1
-- output weekly_work

-- Claimed hours per week from timed_work_entries (all projects, deleted rows excluded). Weeks are Pacific-time weeks.
select date_trunc('week', convert_timezone('UTC', 'America/Los_Angeles', created_at))::date as "week",
       round(sum(time_in_minutes) / 60.0, 1) as "hours",
       count(*) as "entries"
from fivetran_database.postgres_rds_public.timed_work_entries
where user_id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }}))) and deleted_at is null
group by 1
order by 1
