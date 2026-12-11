-- Cell 24: Suspicious teams
-- type SQL, cellId 81933043-1b89-5ce5-98a3-c9ff645ab716
-- output sw_teams

-- Team memberships of every worker on the page: the one-worker app's "Suspicious teams" query for a list of workers.
-- Team memberships that bear on an investigation, with a kind per team:
--   confirmed      named cheater / cheating teams
--   detector_high  LLM Detector - High (project and platform-wide)
--   detector_mid   LLM Detector - Mid
--   suspected      sus / suspicious / suspected lists, LLM flags, LLM purgatory, potential cheaters
--   cleared        LLM Detector - Cleared (permanent and 30 days), "investigations — cleared", false positives. Passing an LLM purgatory test is not a clearing and gets no kind
-- Names that only look alike are removed first ("non-cheaters", "not LLM cheaters", "... minus LLM Cheaters"),
-- and signup auto-grader teams are left out.
-- Reads user_qualifications directly with user_status 0 (member) and 2 (member, but site-blocked):
-- the current-membership view drops status 2, which would hide every blocked worker's teams.
with t as (
  select uq.user_id, q.id, q.name, uq.created_at,
         regexp_replace(q.name, 'non[- ]?cheat[a-z]*|not llm cheat[a-z]*|minus llm ch[a-z]*', '', 1, 0, 'i') as n
  from fivetran_database.postgres_rds_public.user_qualifications uq
  join fivetran_database.postgres_rds_public.qualifications q on q.id = uq.qualification_id
  where uq.user_id in ({{ sw_user_ids | array }})
    and uq.user_status in (0, 2)
    and uq.deleted_at is null
    and not coalesce(uq._fivetran_deleted, false)
    and q.deleted_at is null
    and not coalesce(q._fivetran_deleted, false)
), k as (
  select user_id, id, name, created_at, case
    when regexp_instr(n, 'auto-grader|llm judged|honeypot pilot|^vetted |^completed llm purgatory|^removed from .*purgatory|passed.*llm[- ]purgatory', 1, 1, 0, 'i') > 0 then null
    when regexp_instr(n, 'llm detector.*cleared|false positive llm|investigations.*cleared', 1, 1, 0, 'i') > 0 then 'cleared'
    when regexp_instr(n, 'llm detector.*high', 1, 1, 0, 'i') > 0 then 'detector_high'
    when regexp_instr(n, 'llm detector.*mid', 1, 1, 0, 'i') > 0 then 'detector_mid'
    when regexp_instr(n, '\\bsus\\b|suspicious|suspect|potential[a-z ]*cheat|high risk|purgatory|flag|concern', 1, 1, 0, 'i') > 0
     and regexp_instr(n, 'llm|cheat|\\bsus\\b|suspicious', 1, 1, 0, 'i') > 0 then 'suspected'
    when regexp_instr(n, 'cheater|cheating', 1, 1, 0, 'i') > 0 then 'confirmed'
  end as kind
  from t
)
select user_id as "user_id", id as "qualification_id", name as "team_name", kind as "kind", created_at as "added_at"
from k
where kind is not null
order by user_id, decode(kind, 'confirmed', 1, 'detector_high', 2, 'detector_mid', 3, 'suspected', 4, 5), name
