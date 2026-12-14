-- Cell 45: AI detection scores
-- type SQL, cellId 56d71471-5368-4dd0-b9de-2c47f7b43cdc
-- output ai_scores

-- AI-detection z-score: work_reviews review_kind 19 (text_and_behavior), one z-score per scored response, all time.
-- Worker score = mean of the per-response z-scores. Bands (as in the original Investigation UI):
-- < 2.1 nominal, 2.1-3 likely LLM use, > 3 very likely LLM use.
-- 2026-12-08: the worker's responses and their reviews are read once (before: the same join three times and the responses a fourth). Same columns, same numbers.
with tr as (
  select id, status from fivetran_database.postgres_rds_public.task_responses where user_id = {{ worker_user_id }}
),
wr as (
  select w.task_response_id, w.review_kind, w.score
  from fivetran_database.postgres_rds_public.work_reviews w join tr on tr.id = w.task_response_id
  where w.review_kind in (17, 19) and w.score is not null and not coalesce(w._fivetran_deleted, false)
)
select count_if(review_kind = 19) as "n",
       count(distinct iff(review_kind = 19, task_response_id, null)) as "n_responses",
       (select count(*) from tr where status in (2, 5, 7, 9)) as "n_submitted",
       avg(iff(review_kind = 19, score, null)) as "z_avg",
       median(iff(review_kind = 19, score, null)) as "z_median",
       count_if(review_kind = 19 and score >= {{ WIS_Z_YELLOW }}) as "n_21",
       count_if(review_kind = 19 and score > {{ WIS_Z_RED }}) as "n_3",
       -- Pangram (review_kind 17, ai_detection_score_pangram): one 0-1 score per scored field, all time. Shown as a comparison line only; few projects run it.
       avg(iff(review_kind = 17, score, null)) as "avg_pangram",
       count(distinct iff(review_kind = 17, task_response_id, null)) as "n_pangram"
from wr
