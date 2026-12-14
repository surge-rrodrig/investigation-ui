-- Cell 37: Analysis: writing style
-- type SQL, cellId 86705a60-9e12-5459-b23a-951e20c884c2
-- output sw_style

-- Writing style per worker on the page (the one-worker app's "Writing style: pasted against typed", grouped by worker): pasted fields against the fields with no logged
-- paste (typed), in the analyzed window. Fields the worker writes only, 80 characters or more. pasted = a logged paste covers half or more of the field; typed = no paste logged.
with f as (
  select upper(r.euid) as euid, r.task_response_id, r.item_id, r.project_id, r.root_text, r.root_len,
         (select max(p.root_field_covered_pct) from HEX_DATA.__WORKER_INVESTIGATION.paste_retention p where p.task_response_id = r.task_response_id and p.dest_item_id = r.item_id) as cov,
         (select count(*) from HEX_DATA.__WORKER_INVESTIGATION.events e where e.task_response_id = r.task_response_id and e.dest_item_id = r.item_id and e.action = 'pasted') as pastes
  from HEX_DATA.__WORKER_INVESTIGATION.root_field_text r
  join HEX_DATA.__WORKER_INVESTIGATION.field_purpose_active fp on fp.project_id = r.project_id and fp.dest_item_id = r.item_id and fp.purpose in ('worker_writing', 'ai_prompt')
  where upper(r.euid) in ({{ sw_euids | array }}) and r.root_len >= {{ WIS_STYLE_MIN_CHARS }}
),
g as (
  select *, iff(pastes = 0, 'typed', iff(cov >= {{ WIS_STYLE_PASTED_MIN_PCT }}, 'pasted', null)) as how,
         regexp_count(root_text, '[“”‘’—–…]') as special,
         regexp_count(root_text, ' i | i\'|  |[.!?] [a-z]|,[A-Za-z]') as slips
  from f
)
select euid as "euid", count_if(how = 'typed') as "typed_n", count_if(how = 'pasted') as "pasted_n",
       count_if(how = 'typed' and special > 0) as "typed_special_n", count_if(how = 'pasted' and special > 0) as "pasted_special_n",
       round(1000 * sum(iff(how = 'typed', slips, 0)) / nullif(sum(iff(how = 'typed', root_len, 0)), 0), 1) as "typed_slips_per_k",
       round(1000 * sum(iff(how = 'pasted', slips, 0)) / nullif(sum(iff(how = 'pasted', root_len, 0)), 0), 1) as "pasted_slips_per_k",
       to_json(array_slice(array_agg(iff(how = 'pasted' and special > 0, object_construct('p', project_id, 'r', task_response_id, 'i', item_id), null)) within group (order by special desc), 0, 5)) as "special_top"
from g
where {{ sw_version }} <> ''      -- the pipeline's stamp: read again only after a pipeline run has written (see "Data version")
group by 1
