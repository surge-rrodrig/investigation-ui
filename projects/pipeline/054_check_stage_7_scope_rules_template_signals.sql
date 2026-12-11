-- Cell 54: Check: stage 7 scope, rules, template, signals
-- type SQL, cellId 60ff9f66-0de1-48b9-9a86-ece356f71d1c
-- output wi_df_check_stage_7_scope_rules_template_signa

-- {{ RUN_ID | sqlsafe }}
-- {{ wi_done_views_b | sqlsafe }}
SELECT 'set aside by class' AS K, SET_ASIDE_CLASS AS A, SUM(ROWS_SET_ASIDE)::string || ' rows on ' || COUNT(DISTINCT PROJECT_ID)::string || ' projects' AS B, NULL AS C FROM HEX_DATA.__WORKER_INVESTIGATION.SET_ASIDE_SUMMARY GROUP BY SET_ASIDE_CLASS
UNION ALL SELECT 'scope: tasks / delivered / rejected / with reviewer version / log from root', COUNT(*)::string, COUNT_IF(STATUS_CLASS = 'delivered')::string || ' / ' || COUNT_IF(STATUS_CLASS = 'rejected')::string, COUNT_IF(ROOT_RESPONSE_ID <> TASK_RESPONSE_ID)::string || ' / ' || COUNT_IF(LOG_SOURCE_RESPONSE_ID <> TASK_RESPONSE_ID)::string FROM HEX_DATA.__WORKER_INVESTIGATION.RESP_SCOPE
UNION ALL SELECT 'events: pastes / capped / true length of capped (min-max)', COUNT_IF(ACTION = 'pasted')::string, COUNT_IF(ACTION = 'pasted' AND TEXT_CAPPED)::string, MIN(IFF(TEXT_CAPPED, TRUE_TEXT_LENGTH, NULL))::string || ' - ' || MAX(IFF(TEXT_CAPPED, TRUE_TEXT_LENGTH, NULL))::string FROM HEX_DATA.__WORKER_INVESTIGATION.EVENTS
UNION ALL SELECT 'rule text watch: projects / changed in window / responses submitted before a change', COUNT(*)::string, COUNT_IF(CHANGED_IN_WINDOW)::string, SUM(RESPONSES_SUBMITTED_BEFORE_A_CHANGE)::string FROM HEX_DATA.__WORKER_INVESTIGATION.RULE_TEXT_WATCH
UNION ALL SELECT 'template fields: total / app-filled / deliverable / paste-disabled / copy button', COUNT(*)::string, COUNT_IF(APP_FILLED)::string || ' / ' || COUNT_IF(IS_DELIVERABLE)::string, COUNT_IF(PASTE_DISABLED)::string || ' / ' || COUNT_IF(HAS_COPY_BUTTON)::string FROM HEX_DATA.__WORKER_INVESTIGATION.TEMPLATE_FIELDS
UNION ALL SELECT 'field rules by state / purpose source', COALESCE(RULE_STATE, '(none)') || ' / ' || COALESCE(PURPOSE_SOURCE, '(none)'), COUNT(*)::string, NULL FROM HEX_DATA.__WORKER_INVESTIGATION.FIELD_PURPOSE_ACTIVE GROUP BY 2
UNION ALL SELECT 'paste signals by event class / signal', EVENT_CLASS, COUNT(*)::string, SIGNAL FROM HEX_DATA.__WORKER_INVESTIGATION.PASTE_SIGNAL_EVENTS GROUP BY EVENT_CLASS, SIGNAL
UNION ALL SELECT 'inference skipped (inference-off runs): run / step', RUN_ID || ' / ' || STEP, ITEMS_SKIPPED::string, NULL FROM HEX_DATA.__WORKER_INVESTIGATION.INFERENCE_SKIPPED QUALIFY RUN_ID = MAX(RUN_ID) OVER ()
UNION ALL SELECT 'artifact conforms answers: pairs / true (>= 0.6)', COUNT(*)::string, COUNT_IF(NOUL >= 0.6)::string, NULL FROM HEX_DATA.__WORKER_INVESTIGATION.ARTIFACT_CONFORMS
