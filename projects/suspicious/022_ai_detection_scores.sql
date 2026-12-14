-- Cell 22: AI detection scores
-- type SQL, cellId 3893620f-e7ad-53dc-a26e-17a6b5239dcd
-- output sw_ai_scores

-- AI-detection z-score per worker on the page (the one-worker app's "AI detection scores", grouped by worker): work_reviews review_kind 19, one z-score per scored
-- response, all time. Worker score = mean of the per-response z-scores. Bands: < 2.1 nominal, 2.1-3 likely LLM use, > 3 very likely LLM use.
with tr as (
  select id, user_id, status from fivetran_database.postgres_rds_public.task_responses where user_id in ({{ sw_user_ids | array }})
),
wr as (
  select tr.user_id, w.task_response_id, w.score
  from fivetran_database.postgres_rds_public.work_reviews w join tr on tr.id = w.task_response_id
  where w.review_kind = 19 and w.score is not null and not coalesce(w._fivetran_deleted, false)
),
sub as (select user_id, count_if(status in (2, 5, 7, 9)) as n_submitted from tr group by 1)
select sub.user_id as "user_id",
       count(wr.score) as "n",
       count(distinct wr.task_response_id) as "n_responses",
       max(sub.n_submitted) as "n_submitted",
       avg(wr.score) as "z_avg",
       median(wr.score) as "z_median",
       count_if(wr.score >= {{ WIS_Z_YELLOW }}) as "n_21",
       count_if(wr.score > {{ WIS_Z_RED }}) as "n_3"
from sub left join wr on wr.user_id = sub.user_id
group by sub.user_id
