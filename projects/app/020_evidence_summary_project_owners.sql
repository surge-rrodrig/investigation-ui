-- Cell 20: Evidence summary: project owners
-- type SQL, cellId 5b1f6c0e-3a54-4d0e-9a55-6f0c2c7d9e11
-- output wi_evidence_owners

-- Evidence summary: owner of each project that holds evidence hits (smoking gun or strong sign) for the selected worker, for the "FYI project owners" line
-- (posting guidelines for #worker-quality-investigations: tag the owner of every project cited as evidence). Owner = the project's user on the platform.
select e.project_id as "project_id",
       any_value(trim(coalesce(u.first_name, '') || ' ' || coalesce(u.last_name, ''))) as "owner_name",
       count(*) as "hits",
       count_if(e.category = 'ai_use') as "ai_hits"
from HEX_DATA.__WORKER_INVESTIGATION.evidence_t e
join fivetran_database.postgres_rds_public.projects p on p.id = e.project_id
join fivetran_database.postgres_rds_public.users u on u.id = p.user_id
where upper(e.euid) = upper({{ worker_euid }})
  and e.tier <= {{ WIS_EVIDENCE_MAX_TIER }}
  and {{ wi_version }} <> ''      -- the pipeline's stamp: read again only after a pipeline run has written (see "LLM signals: data version")
group by e.project_id
