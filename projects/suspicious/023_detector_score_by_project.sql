-- Cell 23: Detector score by project
-- type SQL, cellId 737a4b06-b3e6-5c27-b0ab-627265e71518
-- output sw_project_scores

-- Detector score by project, per worker on the page (the one-worker app's "Detector score by project", grouped by worker): the AI-detection z-scores
-- (work_reviews review_kind 19, one per scored response, all time) grouped by project. Flagged: 2.1 or more; very likely: above 3.
-- first3_flagged counts how many of the worker's first three scored responses on the project were flagged.
with s as (
  select tr.user_id, tr.project_id, wr.task_response_id, max(wr.score) as z, min(coalesce(tr.completed_at, tr.created_at)) as at
  from fivetran_database.postgres_rds_public.work_reviews wr
  join fivetran_database.postgres_rds_public.task_responses tr on tr.id = wr.task_response_id
  where tr.user_id in ({{ sw_user_ids | array }})
    and wr.review_kind = 19 and wr.score is not null and not coalesce(wr._fivetran_deleted, false)
  group by 1, 2, 3
),
o as (select s.*, row_number() over (partition by user_id, project_id order by at, task_response_id) as rn from s)
select o.user_id as "user_id", o.project_id as "project_id", p.name as "project_name", max(u.euid) as "euid",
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
group by 1, 2, 3
qualify row_number() over (partition by o.user_id order by count_if(o.z >= {{ WIS_Z_YELLOW }}) / count(*) desc, count(*) desc) <= {{ WIS_PROJECT_SCORES_MAX_ROWS }}
order by 1, "flagged" / count(*) desc, "scored" desc
