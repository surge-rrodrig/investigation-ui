-- Cell 34: Worker profile
-- type SQL, cellId 01a22cab-bb37-7565-bc70-85a9f64837a6
-- output worker_profile

with tw as (
  select user_id,
         sum(time_in_minutes) / 60.0 as total_hours,
         min(created_at) as first_work_at,
         max(created_at) as last_work_at,
         count(distinct convert_timezone('UTC', 'America/Los_Angeles', created_at)::date) as days_worked
  from fivetran_database.postgres_rds_public.timed_work_entries
  where deleted_at is null and user_id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }})))
  group by 1
),
-- the newest completed task response, same statuses as "Recent work" (2026-12-10: "Last work" also counts task work, not only time reports); bounded on created_at like every scan of this table
lr as (
  select user_id, max(completed_at) as last_response_at
  from fivetran_database.postgres_rds_public.task_responses
  where user_id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }})))
    and status in (2, 5, 7, 9) and completed_at is not null and created_at >= dateadd('day', -{{ WIS_WORK_LOOKBACK_DAYS }}, sysdate())
  group by 1
)
select dw.id as "user_id",
       dw.euid as "euid",
       dw.first_name as "first_name",
       dw.last_name as "last_name",
       dw.approval_status as "approval_status",
       dw.soft_banned as "soft_banned",
       dw.cohort_group as "cohort_group",
       dw.cohort as "cohort",
       dw.created_at as "created_at",
       dw.approved_for_work_at as "approved_for_work_at",
       dw.site_blocked_at as "site_blocked_at",
       dw.signup_country_code as "signup_country",
       dw.idv_country_code as "idv_country",
       dw.last_signin_country_code as "last_signin_country",
       dw.latest_idv_status as "idv_status",
       array_size(array_distinct(array_construct_compact(dw.signup_country_code, dw.idv_country_code, dw.last_signin_country_code))) as "distinct_countries",
       coalesce(tw.total_hours, 0) as "total_hours",
       tw.first_work_at as "first_work_at",
       greatest_ignore_nulls(tw.last_work_at, lr.last_response_at) as "last_work_at",
       coalesce(tw.days_worked, 0) as "days_worked"
from analytics.public.dim_workers dw
left join tw on tw.user_id = dw.id
left join lr on lr.user_id = dw.id
where dw.id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }})))
