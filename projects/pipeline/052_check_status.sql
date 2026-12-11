-- Cell 52: Check: STATUS
-- type SQL, cellId 004b0e85-2485-4033-a976-479c53b9d84c
-- output wi_df_check_status

-- {{ RUN_ID | sqlsafe }}
-- {{ wi_done_views_b | sqlsafe }}
SELECT * FROM HEX_DATA.__WORKER_INVESTIGATION.STATUS
