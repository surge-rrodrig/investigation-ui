-- Cell 53: Linked accounts: standing
-- type SQL, cellId 38e94040-7a91-40db-80ce-ae3b030d8a97
-- output linked_standing

-- Linked accounts: standing (2026-12-08). For the accounts found by "Linked accounts": blocked, soft-banned, and how many cheating / detector / suspected teams each is on
-- (same team kinds as the Teams tab). The account ids are written into the query as literals (linked_ids_sql, built and checked in "Linked accounts: ids"):
-- inside the one query, Snowflake grouped all 164 million qualification rows before it looked at which accounts were wanted.
with t as (
select uq.user_id as "user_id",
         count_if(kind = 'confirmed') as "team_cheating", count_if(kind = 'detector_high') as "team_detector_high", count_if(kind in ('detector_mid', 'suspected')) as "team_suspected"
  from (
    select uq.user_id, case
        when regexp_instr(n, 'auto-grader|llm judged|honeypot pilot|^vetted |^completed llm purgatory|^removed from .*purgatory|passed.*llm[- ]purgatory', 1, 1, 0, 'i') > 0 then null
        when regexp_instr(n, 'llm detector.*cleared|false positive llm|investigations.*cleared', 1, 1, 0, 'i') > 0 then 'cleared'
        when regexp_instr(n, 'llm detector.*high', 1, 1, 0, 'i') > 0 then 'detector_high'
        when regexp_instr(n, 'llm detector.*mid', 1, 1, 0, 'i') > 0 then 'detector_mid'
        when regexp_instr(n, '\\bsus\\b|suspicious|suspect|potential[a-z ]*cheat|high risk|purgatory|flag|concern', 1, 1, 0, 'i') > 0
         and regexp_instr(n, 'llm|cheat|\\bsus\\b|suspicious', 1, 1, 0, 'i') > 0 then 'suspected'
        when regexp_instr(n, 'cheater|cheating', 1, 1, 0, 'i') > 0 then 'confirmed'
      end as kind
    from (
      select uq.user_id, regexp_replace(q.name, 'non[- ]?cheat[a-z]*|not llm cheat[a-z]*|minus llm ch[a-z]*', '', 1, 0, 'i') as n
      from fivetran_database.postgres_rds_public.user_qualifications uq
      join fivetran_database.postgres_rds_public.qualifications q on q.id = uq.qualification_id
      where uq.user_id in ({{ linked_ids_sql | sqlsafe }}) and uq.user_status in (0, 2) and uq.deleted_at is null and not coalesce(uq._fivetran_deleted, false)
        and q.deleted_at is null and not coalesce(q._fivetran_deleted, false)
    ) uq
  ) uq
  group by 1
),
w as (
  select id, approval_status, site_blocked_at, soft_banned from analytics.public.dim_workers where id in ({{ linked_ids_sql | sqlsafe }})
)
select coalesce(w.id, t."user_id") as "user_id", w.approval_status as "approval_status", w.site_blocked_at as "blocked_at", coalesce(w.soft_banned, false) as "soft_banned",
       coalesce(t."team_cheating", 0) as "team_cheating", coalesce(t."team_detector_high", 0) as "team_detector_high", coalesce(t."team_suspected", 0) as "team_suspected"
from w full outer join t on t."user_id" = w.id
where {{ linked_n }} > 0
