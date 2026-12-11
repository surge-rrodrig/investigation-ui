-- Cell 40: Platform flags
-- type SQL, cellId 0de55936-f15b-4486-ba1a-de3f96bb1911
-- output platform_flags

-- Platform detector flags on the worker's responses, all time: work_reviews review_kind 15 (autotyper detected)
-- and 16 (AI agent detected). A row exists only when the detector fired (score is always 1).
-- Read live from the platform, so the header chips show before any analysis has run.
select count(distinct iff(wr.review_kind = 15, wr.task_response_id, null)) as "autotyper_n",
       max(iff(wr.review_kind = 15, wr.created_at, null)) as "autotyper_last",
       count(distinct iff(wr.review_kind = 16, wr.task_response_id, null)) as "ai_agent_n",
       max(iff(wr.review_kind = 16, wr.created_at, null)) as "ai_agent_last"
from fivetran_database.postgres_rds_public.work_reviews wr
join fivetran_database.postgres_rds_public.task_responses tr on tr.id = wr.task_response_id
where tr.user_id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }})))
  and wr.review_kind in (15, 16)
  and not coalesce(wr._fivetran_deleted, false)
