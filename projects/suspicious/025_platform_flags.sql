-- Cell 25: Platform flags
-- type SQL, cellId e69a54a9-ea32-5b74-a162-42b2dc972c23
-- output sw_platform_flags

-- Platform detector flags per worker on the page, all time: work_reviews review_kind 15 (autotyper detected) and 16 (AI agent detected).
select tr.user_id as "user_id",
       count(distinct iff(wr.review_kind = 15, wr.task_response_id, null)) as "autotyper_n",
       max(iff(wr.review_kind = 15, wr.created_at, null)) as "autotyper_last",
       count(distinct iff(wr.review_kind = 16, wr.task_response_id, null)) as "ai_agent_n",
       max(iff(wr.review_kind = 16, wr.created_at, null)) as "ai_agent_last"
from fivetran_database.postgres_rds_public.work_reviews wr
join fivetran_database.postgres_rds_public.task_responses tr on tr.id = wr.task_response_id
where tr.user_id in ({{ sw_user_ids | array }})
  and wr.review_kind in (15, 16)
  and not coalesce(wr._fivetran_deleted, false)
group by 1
