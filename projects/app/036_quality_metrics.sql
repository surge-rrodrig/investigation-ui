-- Cell 36: Quality metrics
-- type SQL, cellId 01a22cac-19ce-7363-8c5b-7699d5491f99
-- output quality_metrics

-- Latest row per (user, metric type); the replica holds stale duplicates.
select coalesce(mt.type_name, 'type ' || um.type::string) as "metric",
       um.type as "type_code",
       um.value as "value",
       um.updated_at as "last_changed_at"
from fivetran_database.postgres_rds_public.user_metrics um
left join fivetran_database.postgres_rds_public.user_metric_types mt
  on mt.type = um.type and not mt._fivetran_deleted
where um.user_id = (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }})))
  and not um._fivetran_deleted
  and um.type in (2, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 22, 23, 28, 29, 30)
qualify row_number() over (partition by um.user_id, um.type order by um.updated_at desc, um.created_at desc) = 1
order by um.type
