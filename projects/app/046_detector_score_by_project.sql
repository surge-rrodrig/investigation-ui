-- Cell 46: Detector score by project
-- type SQL, cellId efc4c983-6ce0-40a6-a4c3-fb40f63e5d95
-- output project_scores

-- Detector score by project (2026-12-04): the worker's AI-detection z-scores (work_reviews review_kind 19, one per scored response, all time) grouped by project.
-- "Flagged" uses the same bands as the AI analysis card: 2.1 or more is likely LLM use, above 3 is very likely.
-- first3_flagged counts how many of the worker's first three scored responses on the project were flagged (logbook: three of three predicts the rest).
with s as (
  select tr.user_id, tr.project_id, wr.task_response_id, max(wr.score) as z, min(coalesce(tr.completed_at, tr.created_at)) as at
  from fivetran_database.postgres_rds_public.work_reviews wr
  join fivetran_database.postgres_rds_public.task_responses tr on tr.id = wr.task_response_id
  where tr.user_id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }})))
    and wr.review_kind = 19 and wr.score is not null and not coalesce(wr._fivetran_deleted, false)
  group by 1, 2, 3
),
o as (select s.*, row_number() over (partition by project_id order by at, task_response_id) as rn from s)
select o.project_id as "project_id", p.name as "project_name", max(u.euid) as "euid",
       count(*) as "scored",
       count_if(o.z >= {{ WIS_Z_YELLOW }}) as "flagged",
       count_if(o.z > {{ WIS_Z_RED }}) as "very_likely",
       count_if(o.rn <= 3) as "first3_n",
       count_if(o.rn <= 3 and o.z >= {{ WIS_Z_YELLOW }}) as "first3_flagged",
       avg(o.z) as "z_avg",
       max(o.at) as "last_at"
from o
left join fivetran_database.postgres_rds_public.projects p on p.id = o.project_id
left join fivetran_database.postgres_rds_public.users u on u.id = o.user_id
group by 1, 2
order by "flagged" / count(*) desc, "scored" desc
limit {{ WIS_PROJECT_SCORES_MAX_ROWS }}
