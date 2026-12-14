-- Cell 40: Referrals
-- type SQL, cellId 141ee55f-3ec5-4009-a52e-e28e9d2aed6f
-- output referrals

-- Referrals, one hop each way (2026-12-04): who referred the selected worker, and whom the worker referred, each with their standing.
-- Two sources: the REFERRALS table (rows with a referee) and the older referral code on the user record (INVITED_BY_REFERRAL_CODE = the referrer's REFERRAL_CODE).
with me as (
  select id, nullif(referral_code, '') as code, nullif(invited_by_referral_code, '') as invited_by
  from fivetran_database.postgres_rds_public.users
  where id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }})))
),
x as (
  select 'referred_by' as direction, r.referrer_id as other_id, r.created_at as referred_at
  from fivetran_database.postgres_rds_public.referrals r where r.referee_id = (select id from me) and r.deleted_at is null and not coalesce(r._fivetran_deleted, false)
  union all
  select 'referred', r.referee_id, r.created_at
  from fivetran_database.postgres_rds_public.referrals r where r.referrer_id = (select id from me) and r.referee_id is not null and r.deleted_at is null and not coalesce(r._fivetran_deleted, false)
  union all
  select 'referred_by', u.id, null from fivetran_database.postgres_rds_public.users u where u.referral_code = (select invited_by from me)
  union all
  select 'referred', u.id, u.created_at from fivetran_database.postgres_rds_public.users u where u.invited_by_referral_code = (select code from me)
),
c as (select direction, other_id as id, min(referred_at) as referred_at from x where other_id <> (select id from me) group by 1, 2),
teams as (
  select uq.user_id,
         count_if(kind = 'confirmed') as team_cheating, count_if(kind = 'detector_high') as team_detector_high, count_if(kind in ('detector_mid', 'suspected')) as team_suspected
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
      where uq.user_id in (select id from c) and uq.user_status in (0, 2) and uq.deleted_at is null and not coalesce(uq._fivetran_deleted, false)
        and q.deleted_at is null and not coalesce(q._fivetran_deleted, false)
    ) uq
  ) uq
  group by 1
)
select c.direction as "direction",
       u.euid as "euid",
       c.id as "user_id",
       c.referred_at as "referred_at",
       dw.approval_status as "approval_status",
       dw.site_blocked_at as "blocked_at",
       coalesce(dw.soft_banned, false) as "soft_banned",
       coalesce(t.team_cheating, 0) as "team_cheating",
       coalesce(t.team_detector_high, 0) as "team_detector_high",
       coalesce(t.team_suspected, 0) as "team_suspected",
       (dw.site_blocked_at is not null or coalesce(dw.soft_banned, false) or coalesce(t.team_cheating, 0) > 0 or coalesce(t.team_detector_high, 0) > 0) as "red_flag"
from c
join fivetran_database.postgres_rds_public.users u on u.id = c.id
left join analytics.public.dim_workers dw on dw.id = c.id
left join teams t on t.user_id = c.id
order by c.direction desc, "red_flag" desc, c.referred_at desc nulls last
limit {{ WIS_REFERRALS_MAX_ROWS }}
