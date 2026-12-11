-- Cell 18: Data version
-- type SQL, cellId 026a40d8-b33f-5932-a19d-641431c13c11
-- output sw_version_q

-- When the pipeline last wrote (table EVIDENCE_T_STAMP, replaced at the end of every pipeline run and just before a request is marked done). Always a fresh read.
-- The queries on the pipeline's tables name this value (sw_version), so Hex serves them from its result cache until a run has written, and reads again after.
select to_varchar(max(refreshed_at), 'YYYY-MM-DD HH24:MI:SS.FF3') as "v"
from HEX_DATA.__WORKER_INVESTIGATION.evidence_t_stamp
where {{ sw_tick }} >= 0
