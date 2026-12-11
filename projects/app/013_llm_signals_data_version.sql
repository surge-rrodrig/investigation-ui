-- Cell 13: LLM signals: data version
-- type SQL, cellId 12584b48-6716-4aeb-8768-ca21c4e6699e
-- output wi_version_q

-- When the pipeline last wrote (table EVIDENCE_T_STAMP, replaced at the end of every pipeline run and just before a request is marked done). Always a fresh read.
-- The queries on the pipeline's tables name this value (wi_version), so Hex serves them from its result cache until a run has written, and reads again after.
-- "busy" (2026-12-10): 1 while the worker's latest request is running. It is part of the value the queries name (wi_version), so they read again when a run starts and when it ends.
with b as (
  select count_if(status = 'running') as busy
  from (select status from HEX_DATA.__WORKER_INVESTIGATION.requests
        where trim({{ worker_id }}) <> '' and (upper(euid) = upper(trim({{ worker_id }})) or user_id = trim({{ worker_id }}) or upper(worker) = upper(trim({{ worker_id }})))
        qualify row_number() over (order by requested_at desc) = 1)
)
select to_varchar(max(s.refreshed_at), 'YYYY-MM-DD HH24:MI:SS.FF3') as "v", max(b.busy) as "busy"
from HEX_DATA.__WORKER_INVESTIGATION.evidence_t_stamp s, b
where {{ wi_fresh }} >= 0 and {{ wi_refresh_tick }} >= 0
