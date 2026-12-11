-- Cell 23: Datadog: page views per task
-- type SQL, cellId 7a3e1c90-2b4d-4e6f-8a1b-0c9d8e7f6a02
-- output wi_dd_tasks

-- Datadog page views of the selected worker, one row per task: views, time on the page, time in the foreground, paste actions, and the longest view that has a recording.
with v as (
  select task_id, count(*) as views, sum(time_spent_s) as time_s, sum(foreground_s) as fg_s, sum(rum_pastes) as pastes, sum(rum_paste_chars) as paste_chars, min(started_at) as first_at,
         max_by(session_id, iff(has_replay, time_spent_s, -1)) as session_id, max_by(view_id, iff(has_replay, time_spent_s, -1)) as view_id, boolor_agg(has_replay) as has_replay,
         to_json(array_agg(iff(has_replay, object_construct('s', session_id, 'v', view_id, 'a', date_part(epoch_millisecond, started_at), 'd', time_spent_s), null))) as views_json
  from HEX_DATA.__WORKER_INVESTIGATION.dd_views
  where upper(euid) = upper({{ worker_euid }})
  group by 1
),
s as (
  select lower(task_id) as task_id, any_value(project_name) as project_name, any_value(project_id) as project_id, any_value(task_response_id) as task_response_id
  from HEX_DATA.__WORKER_INVESTIGATION.resp_scope
  where upper(euid) = upper({{ worker_euid }})
  group by 1
)
select v.task_id as "task_id", s.project_name as "project_name", s.project_id as "project_id", s.task_response_id as "task_response_id", (s.task_id is not null) as "in_window",
       v.views as "views", v.time_s as "time_s", v.fg_s as "fg_s", v.pastes as "pastes", v.paste_chars as "paste_chars", v.first_at as "first_at",
       v.session_id as "session_id", v.view_id as "view_id", v.has_replay as "has_replay", v.views_json as "views_json"
from v left join s on s.task_id = v.task_id
where {{ wi_version }} <> ''      -- the pipeline's stamp: read again only after a pipeline run has written (see "LLM signals: data version")
order by v.time_s desc
