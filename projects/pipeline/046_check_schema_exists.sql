-- Cell 46: Check: schema exists
-- type SQL, cellId 5d41771a-e4f0-4f48-ba11-ec38e610ee6a
-- output dataframe_1796165466109

-- {{ RUN_ID | sqlsafe }}
-- {{ wi_done_views_b | sqlsafe }}
SELECT SCHEMA_NAME, SCHEMA_OWNER, CREATED FROM HEX_DATA.INFORMATION_SCHEMA.SCHEMATA WHERE SCHEMA_NAME = '__WORKER_INVESTIGATION'
