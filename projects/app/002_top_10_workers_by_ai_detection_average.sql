-- Cell 2: Top 10 workers by AI-detection average
-- type SQL, cellId d8f68637-1ade-46da-ad5a-a0cb9aae026d
-- output top_workers

-- Worker list (Ruben, 2026-12-04): the hot list the pipeline saves once per UTC day (table HOT_LIST), so the order holds still while someone reviews and every listed worker
-- is analyzed or queued. Who is on it is decided in the private pipeline's Settings (HOT_* settings and the one query there): a submission in the last 30 days, paid plus
-- pending earnings of at least $1,000, at least 3 scored responses, approved and not blocked or soft-banned; ordered by the all-time average AI-detection z-score.
-- Already-cleared workers go to the bottom (Ruben, 2026-12-04): a worker now on a team that records a clearing ("LLM Detector - Cleared" permanent or 30 days,
-- "investigations — cleared", "False Positive LLM Use") keeps their place on the list but sorts after everyone else. Membership is read live, so a clearing made
-- today takes effect on the next load (within the hour, because of the SQL cache), and a lapsed 30-day clearing puts the worker back in score order.
with cleared as (
  select distinct uq.user_id
  from fivetran_database.postgres_rds_public.user_qualifications uq
  join fivetran_database.postgres_rds_public.qualifications q on q.id = uq.qualification_id
  where uq.user_status in (0, 2) and uq.deleted_at is null and not coalesce(uq._fivetran_deleted, false)
    and q.deleted_at is null and not coalesce(q._fivetran_deleted, false)
    and regexp_instr(q.name, 'llm detector.*cleared|false positive llm|investigations.*cleared', 1, 1, 0, 'i') > 0
)
select h.euid as "euid",
       -- the dropdown text: one catalog template per variant, its {z}, {n} and {euid} filled here
       replace(replace(replace(iff(c.user_id is not null, {{ WI_WORDING['nav.worker_option.cleared'] }}, {{ WI_WORDING['nav.worker_option'] }}),
               '{z}', to_varchar(round(h.z_avg, 2), 'FM90.00')), '{n}', h.n_responses::string), '{euid}', h.euid) as "label",
       h.z_avg as "z_avg",
       (c.user_id is not null) as "cleared"
from HEX_DATA.__WORKER_INVESTIGATION.HOT_LIST h
left join cleared c on c.user_id = h.user_id
where h.list_date = (select max(list_date) from HEX_DATA.__WORKER_INVESTIGATION.HOT_LIST)
order by (c.user_id is not null), h.list_rank
