-- Cell 28: Untrusted input and paste signals
-- type SQL, cellId bd3a9dc2-9544-5aaf-8802-a1842da77426
-- output sw_input_ratios

-- Untrusted input and paste signals per worker on the page, over responses created in the last 6 months (the one-worker app's "Untrusted input ratio" and
-- "Paste signals", read in one pass and grouped by worker). Untrusted ratio: untrustedInputEvents / keyPresses over responses carrying both keys.
-- Paste ratio: share of the responses that carry numPasteSignals with at least one paste signal.
with r as (
  select tr.user_id,
         (tr.metadata:keyPresses is not null and tr.metadata:untrustedInputEvents is not null) as both_keys,
         try_to_number(tr.metadata:keyPresses::string) as key_presses,
         try_to_number(tr.metadata:untrustedInputEvents::string) as untrusted_events,
         (tr.metadata:numPasteSignals is not null) as paste_key,
         try_to_number(tr.metadata:numPasteSignals::string) as paste_n
  from fivetran_database.postgres_rds_public.task_responses tr
  where tr.user_id in ({{ sw_user_ids | array }})
    and tr.created_at >= dateadd(month, -{{ WIS_SIGNALS_LOOKBACK_MONTHS }}, current_timestamp())
)
select user_id as "user_id",
       count(*) as "responses_in_window",
       count_if(both_keys) as "responses_with_both_keys",
       sum(iff(both_keys, untrusted_events, null)) / nullif(sum(iff(both_keys, key_presses, null)), 0) as "untrusted_ratio",
       count_if(both_keys and untrusted_events > key_presses) as "untrusted_exceeds_total",
       count_if(paste_key) as "responses_with_key",
       count_if(paste_key and paste_n > 0) as "responses_with_paste",
       count_if(paste_key and paste_n > 0) / nullif(count_if(paste_key), 0) as "paste_ratio"
from r
group by 1
