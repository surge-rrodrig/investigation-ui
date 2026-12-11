-- Cell 34: Earnings summary
-- type SQL, cellId 01a22cab-e5c6-7203-a7ad-865713ff8eea
-- output earnings_summary

-- work_logs.amount_in_cents is whole cents; converted to dollars here.
-- Earned = PAID logs (status 2). user_metrics total_earnings (type 2) is a different number: paid plus pending, in cents, as of its last update.
-- Pending = UNPAID (1, awaiting approval) + PENDING (3, payout in flight). REJECTED (4) and STALE (5) excluded.
select coalesce(sum(case when status = 2 then amount_in_cents end), 0) / 100.0 as "earned_usd",
       coalesce(sum(case when status in (1, 3) then amount_in_cents end), 0) / 100.0 as "pending_usd"
from fivetran_database.postgres_rds_public.work_logs
where user_id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }})))
  and deleted_at is null
  and not _fivetran_deleted
