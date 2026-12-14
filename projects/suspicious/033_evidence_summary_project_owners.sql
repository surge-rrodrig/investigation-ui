-- Cell 33: Evidence summary: project owners
-- type SQL, cellId 4efa256d-53f6-5e84-9a3e-93a0bf07573f
-- output sw_owners

-- Evidence summary: owner of each project that holds evidence hits (smoking gun or strong sign), per worker on the page (the one-worker app's "Evidence summary: project owners",
-- grouped by worker), for the "FYI project owners" line. Owner = the project's user on the platform.
select upper(e.euid) as "euid", e.project_id as "project_id",
       any_value(trim(coalesce(u.first_name, '') || ' ' || coalesce(u.last_name, ''))) as "owner_name",
       count(*) as "hits",
       count_if(e.category = 'ai_use') as "ai_hits"
from HEX_DATA.__WORKER_INVESTIGATION.evidence_t e
join fivetran_database.postgres_rds_public.projects p on p.id = e.project_id
join fivetran_database.postgres_rds_public.users u on u.id = p.user_id
where upper(e.euid) in ({{ sw_euids | array }})
  and e.tier <= {{ WIS_EVIDENCE_MAX_TIER }}
  and {{ sw_version }} <> ''      -- the pipeline's stamp: read again only after a pipeline run has written (see "Data version")
group by 1, 2
