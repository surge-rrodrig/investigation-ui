-- Cell 26: AI agent inputs
-- type SQL, cellId cdab7144-cf5c-5d46-ad59-24017ba2ef5d
-- output sw_agent_inputs

-- AI agent inputs per worker on the page, all time (the one-worker app's "AI agent inputs", grouped by worker): responses where a browser AI agent element was present
-- on the task page and how many inputs the agent drove. One row per task: the attempt with the most agent-driven inputs. Platform copies are left out.
with r as (
  select tr.user_id, tr.id, tr.task_id, tr.project_id,
         coalesce(try_to_number(tr.metadata:untrustedInputEvents::string), 0) as ev,
         coalesce(tr.completed_at, tr.created_at) as at
  from fivetran_database.postgres_rds_public.task_responses tr
  where tr.user_id in ({{ sw_user_ids | array }})
    and tr.metadata:injectedAiAgentElements is not null
    and tr.metadata:injectedAiAgentElements::string not in ('{}', '[]', '')
    and tr.copied_from_id is null
    and not coalesce(tr._fivetran_deleted, false)
  qualify row_number() over (partition by tr.user_id, tr.task_id order by coalesce(try_to_number(tr.metadata:untrustedInputEvents::string), 0) desc, coalesce(tr.completed_at, tr.created_at) desc) = 1
)
select user_id as "user_id",
       count(*) as "agent_n",
       count_if(ev > 0) as "driven_n",
       coalesce(sum(iff(ev > 0, ev, 0)), 0) as "driven_events",
       max(iff(ev > 0, at, null)) as "driven_last"
from r
group by 1
