-- Cell 43: Untrusted input ratio
-- type SQL, cellId 01a22cac-bb37-76fc-8b08-63bc8d620561
-- output untrusted_input

-- Pooled untrustedInputEvents / keyPresses over responses created in the last 6 months carrying BOTH keys.
-- Not the canonical production-response set: no status / paid-project filter and no edit-chain dedup.
with r as (
  select try_to_number(tr.metadata:keyPresses::string) as key_presses,
         try_to_number(tr.metadata:untrustedInputEvents::string) as untrusted_events
  from fivetran_database.postgres_rds_public.task_responses tr
  where tr.user_id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }})))
    and tr.created_at >= dateadd(month, -{{ WIS_SIGNALS_LOOKBACK_MONTHS }}, current_timestamp())
    and tr.metadata:keyPresses is not null
    and tr.metadata:untrustedInputEvents is not null
)
select (select count(*)
        from fivetran_database.postgres_rds_public.task_responses
        where user_id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }}))) and created_at >= dateadd(month, -{{ WIS_SIGNALS_LOOKBACK_MONTHS }}, current_timestamp())) as "responses_in_window",
       count(*) as "responses_with_both_keys",
       sum(key_presses) as "key_presses",
       sum(untrusted_events) as "untrusted_events",
       sum(untrusted_events) / nullif(sum(key_presses), 0) as "untrusted_ratio",
       count_if(untrusted_events > key_presses) as "untrusted_exceeds_total"
from r
