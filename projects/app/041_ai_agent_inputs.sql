-- Cell 41: AI agent inputs
-- type SQL, cellId c3a1f0b2-6d4e-4a7b-9c1d-2e8f5a6b7c90
-- output ai_agent_inputs

-- AI agent inputs, all time, read live from the platform: the worker's responses where a browser AI agent element was present on the task page
-- (task_responses.metadata.injectedAiAgentElements is a JSON object, agent name -> first seen, "{}" when none) and how many inputs the agent drove
-- (metadata.untrustedInputEvents). One row per task: the attempt with the most agent-driven inputs. Platform copies are left out.
-- The platform's "AI agent detected" flag fires on presence alone; "driven" counts only responses where the agent drove at least one input.
with r as (
  select tr.id, tr.task_id, tr.project_id,
         coalesce(try_to_number(tr.metadata:untrustedInputEvents::string), 0) as ev,
         coalesce(tr.completed_at, tr.created_at) as at
  from fivetran_database.postgres_rds_public.task_responses tr
  where tr.user_id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }})))
    and tr.metadata:injectedAiAgentElements is not null
    and tr.metadata:injectedAiAgentElements::string not in ('{}', '[]', '')
    and tr.copied_from_id is null
    and not coalesce(tr._fivetran_deleted, false)
  qualify row_number() over (partition by tr.task_id order by coalesce(try_to_number(tr.metadata:untrustedInputEvents::string), 0) desc, coalesce(tr.completed_at, tr.created_at) desc) = 1
)
select count(*) as "agent_n",
       count_if(ev > 0) as "driven_n",
       coalesce(sum(iff(ev > 0, ev, 0)), 0) as "driven_events",
       max(iff(ev > 0, at, null)) as "driven_last",
       to_json(array_slice(array_agg(iff(ev > 0, object_construct('p', project_id, 'r', id, 'n', ev), null)) within group (order by ev desc, at desc), 0, 5)) as "driven_top"
from r
