-- Cell 10: Worker list
-- type SQL, cellId 6671bfe2-d386-5da7-9e1a-5ef63139a29c
-- output sw_list_q

-- The worker list. With IDs typed: the workers those EUIDs or user IDs belong to. Otherwise: the latest hot list, in its order, with already-cleared workers at the bottom
-- (the same list and order as the one-worker app's "Jump to worker").
{% if sw_has_ids %}
select upper(u.euid) as "euid", u.id as "user_id", null::number as "list_rank", null::float as "z_avg", null::number as "n_responses", false as "cleared"
from fivetran_database.postgres_rds_public.users u
where upper(u.euid) in ({{ sw_tok_upper | array }}) or u.id in ({{ sw_tok_lower | array }})
{% else %}
with cleared as (
  select distinct uq.user_id
  from fivetran_database.postgres_rds_public.user_qualifications uq
  join fivetran_database.postgres_rds_public.qualifications q on q.id = uq.qualification_id
  where uq.user_status in (0, 2) and uq.deleted_at is null and not coalesce(uq._fivetran_deleted, false)
    and q.deleted_at is null and not coalesce(q._fivetran_deleted, false)
    and regexp_instr(q.name, 'llm detector.*cleared|false positive llm|investigations.*cleared', 1, 1, 0, 'i') > 0
)
select upper(h.euid) as "euid", h.user_id as "user_id", h.list_rank as "list_rank", h.z_avg as "z_avg", h.n_responses as "n_responses", (c.user_id is not null) as "cleared"
from HEX_DATA.__WORKER_INVESTIGATION.HOT_LIST h
left join cleared c on c.user_id = h.user_id
where h.list_date = (select max(list_date) from HEX_DATA.__WORKER_INVESTIGATION.HOT_LIST)
order by (c.user_id is not null), h.list_rank
{% endif %}
