-- Cell 44: Paste signals
-- type SQL, cellId 01a22cac-d022-7216-943b-0efb9b255d16
-- output paste_signals

-- Share of task responses (last 6 months) with at least one paste signal; only responses where metadata.numPasteSignals exists.
-- Not the canonical production-response set: no status / paid-project filter and no edit-chain dedup.
select count(*) as "responses_with_key",
       count_if(try_to_number(tr.metadata:numPasteSignals::string) > 0) as "responses_with_paste",
       count_if(try_to_number(tr.metadata:numPasteSignals::string) > 0) / nullif(count(*), 0) as "paste_ratio"
from fivetran_database.postgres_rds_public.task_responses tr
where tr.user_id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }})))
  and tr.created_at >= dateadd(month, -{{ WIS_SIGNALS_LOOKBACK_MONTHS }}, current_timestamp())
  and tr.metadata:numPasteSignals is not null
