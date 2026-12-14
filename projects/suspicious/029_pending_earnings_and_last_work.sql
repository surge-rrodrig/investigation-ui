-- Cell 29: Pending earnings and last work
-- type SQL, cellId 06673978-7374-5129-ace0-20ba9b39f2f8
-- output sw_activity

-- Pending earnings and last work per worker on the page (the one-worker app's "Earnings summary" and "Worker profile", cut down to these two numbers and grouped by worker).
-- Pending = work logs awaiting approval (status 1) or with a payout in flight (3), in dollars. Last work = the later of the newest timed work entry and the newest completed task response
-- (Ruben, 2026-12-10: a worker paid per task has few time reports; before, only the time reports counted).
with wl as (
  select user_id, coalesce(sum(case when status in (1, 3) then amount_in_cents end), 0) / 100.0 as pending_usd,
         coalesce(sum(case when status = 2 then amount_in_cents end), 0) / 100.0 as earned_usd      -- paid logs, for the evidence summary's first line
  from fivetran_database.postgres_rds_public.work_logs
  where user_id in ({{ sw_user_ids | array }}) and deleted_at is null and not _fivetran_deleted
  group by 1
),
tw as (
  select user_id, max(created_at) as last_work_at
  from fivetran_database.postgres_rds_public.timed_work_entries
  where deleted_at is null and user_id in ({{ sw_user_ids | array }})
  group by 1
),
lr as (
  select user_id, max(completed_at) as last_response_at
  from fivetran_database.postgres_rds_public.task_responses
  where user_id in ({{ sw_user_ids | array }}) and status in (2, 5, 7, 9) and completed_at is not null and created_at >= dateadd('day', -{{ WIS_WORK_LOOKBACK_DAYS }}, sysdate())
  group by 1
),
ids as (select user_id from wl union select user_id from tw union select user_id from lr)
select ids.user_id as "user_id", coalesce(wl.pending_usd, 0) as "pending_usd", coalesce(wl.earned_usd, 0) as "earned_usd", greatest_ignore_nulls(tw.last_work_at, lr.last_response_at) as "last_work_at"
from ids left join wl on wl.user_id = ids.user_id left join tw on tw.user_id = ids.user_id left join lr on lr.user_id = ids.user_id
