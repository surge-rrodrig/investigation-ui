-- Cell 48: Check: label distribution
-- type SQL, cellId 3e50e6ad-b680-49a5-addb-ffd37a929ad7
-- output wi_df_check_label_distribution

-- {{ RUN_ID | sqlsafe }}
-- {{ wi_done_views_b | sqlsafe }}
WITH lab AS (SELECT * FROM HEX_DATA.__WORKER_INVESTIGATION.PASTE_LABELS WHERE MODEL = '{{ MODEL | sqlsafe }}' AND PROMPT_VERSION = '{{ PROMPT_VERSION | sqlsafe }}')
SELECT 'distinct keys' AS DIM, LABEL AS K, COUNT(*) AS N, SUM(PROMPT_TOKENS) AS PT, SUM(COMPLETION_TOKENS) AS CT FROM lab GROUP BY 2
UNION ALL SELECT 'distinct keys by purpose / label', FIELD_PURPOSE || ' / ' || LABEL, COUNT(*), NULL, NULL FROM lab GROUP BY 2
UNION ALL SELECT 'paste events', COALESCE(PASTE_LABEL, '(not labelled)'), COUNT(*), NULL, NULL FROM HEX_DATA.__WORKER_INVESTIGATION.PASTE_EVENTS_LABELLED GROUP BY 2
UNION ALL SELECT 'paste events by purpose / label', COALESCE(FIELD_PURPOSE, '(no purpose)') || ' / ' || COALESCE(PASTE_LABEL, '(not labelled)'), COUNT(*), NULL, NULL FROM HEX_DATA.__WORKER_INVESTIGATION.PASTE_EVENTS_LABELLED GROUP BY 2
ORDER BY 1, 3 DESC
