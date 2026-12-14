-- Cell 36: Analysis: scope
-- type SQL, cellId 387278df-ccbf-5d0e-9273-d3967f6fdccf
-- output sw_scope

-- Scope counts per worker on the page, read by the analysis cards (the one-worker app's "LLM signals: verdict scope", grouped by worker). A worker with no row has not been analyzed.
with ids as (select upper(euid) as euid from HEX_DATA.__WORKER_INVESTIGATION.workers_analysed where upper(euid) in ({{ sw_euids | array }}) and {{ sw_version }} <> '' group by 1),
w as (select upper(euid) as euid, min(window_start) as window_start, max(window_end) as window_end, max(last_run_at) as last_run_at from HEX_DATA.__WORKER_INVESTIGATION.workers_analysed where upper(euid) in ({{ sw_euids | array }}) group by 1),
rs as (select upper(euid) as euid, count(*) as tasks, count(distinct project_id) as projects, count_if(log_events >= {{ WIS_LOG_EVENTS_LIMIT }}) as log_limit_hits from HEX_DATA.__WORKER_INVESTIGATION.resp_scope where upper(euid) in ({{ sw_euids | array }}) group by 1),
sa as (select upper(euid) as euid, count(*) as n from HEX_DATA.__WORKER_INVESTIGATION.set_aside where upper(euid) in ({{ sw_euids | array }}) group by 1),
tx as (select upper(r.euid) as euid, count(distinct r.task_id) as n from HEX_DATA.__WORKER_INVESTIGATION.resp_scope r join HEX_DATA.__WORKER_INVESTIGATION.root_field_text f on f.task_response_id = r.task_response_id
       where upper(r.euid) in ({{ sw_euids | array }}) and f.root_len > 0 group by 1),
rv as (select upper(r.euid) as euid, count(distinct r.task_id) as n from HEX_DATA.__WORKER_INVESTIGATION.resp_scope r join HEX_DATA.__WORKER_INVESTIGATION.review_events v on v.task_response_id = r.task_response_id
       where upper(r.euid) in ({{ sw_euids | array }})
         and ((v.source = 'task_response_version' and v.reviewed and coalesce(v.review_score, v.review_score_for_current) is not null and coalesce(v.comment_text, '') not ilike 'Auto-QC%')
              or (v.source = 'work_review' and v.review_kind in (2, 5, 9))) group by 1),
tu as (select upper(euid) as euid, count(*) as n from HEX_DATA.__WORKER_INVESTIGATION.time_units where upper(euid) in ({{ sw_euids | array }}) and not coalesce(admin_entered, false) group by 1),
-- projects where AI use could not be checked (callback shells, or no field rules): JSON list of {p: project name, n: responses, note, k: the note's catalog key, a: its values}
un as (select upper(euid) as euid, to_json(array_agg(object_construct('p', project_name, 'n', responses, 'note', ai_use_note, 'k', o_:AI_USE_NOTE_KEY, 'a', o_:AI_USE_NOTE_ARGS)) within group (order by responses desc)) as unchecked
       from (select *, object_construct(*) as o_ from HEX_DATA.__WORKER_INVESTIGATION.project_shape where upper(euid) in ({{ sw_euids | array }}) and ai_use_note is not null) group by 1)
select ids.euid as "euid", coalesce(rs.tasks, 0) as "tasks", coalesce(rs.projects, 0) as "projects", coalesce(sa.n, 0) as "set_aside_rows",
       w.window_start as "window_start", w.window_end as "window_end", w.last_run_at as "last_run_at",
       coalesce(tx.n, 0) as "tasks_with_text", coalesce(rv.n, 0) as "tasks_reviewed", coalesce(rs.log_limit_hits, 0) as "log_limit_hits", coalesce(tu.n, 0) as "time_reports",
       un.unchecked as "unchecked"
from ids
left join w on w.euid = ids.euid left join rs on rs.euid = ids.euid left join sa on sa.euid = ids.euid left join tx on tx.euid = ids.euid
left join rv on rv.euid = ids.euid left join tu on tu.euid = ids.euid left join un on un.euid = ids.euid
