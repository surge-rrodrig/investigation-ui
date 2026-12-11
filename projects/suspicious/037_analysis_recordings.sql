-- Cell 37: Analysis: recordings
-- type SQL, cellId cf950eb2-88b1-533b-bc2d-8fd71d038668
-- output sw_dd_tasks

-- Datadog recordings per task, for every worker on the page: the views of a task that have a recording, so an evidence line can link to the recording at its moment
-- (the one-worker app's "Datadog: page views per task", cut down to what the links need).
select upper(euid) as "euid", task_id as "task_id",
       max_by(session_id, iff(has_replay, time_spent_s, -1)) as "session_id", max_by(view_id, iff(has_replay, time_spent_s, -1)) as "view_id", boolor_agg(has_replay) as "has_replay",
       to_json(array_agg(iff(has_replay, object_construct('s', session_id, 'v', view_id, 'a', date_part(epoch_millisecond, started_at), 'd', time_spent_s), null))) as "views_json"
from HEX_DATA.__WORKER_INVESTIGATION.dd_views
where upper(euid) in ({{ sw_euids | array }}) and {{ sw_version }} <> ''      -- the pipeline's stamp: read again only after a pipeline run has written (see "Data version")
group by 1, 2
having boolor_agg(has_replay)
