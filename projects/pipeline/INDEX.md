# Worker Investigation – pipeline (private): cells in notebook order

| # | Type | Label | Output | App tab | File |
|---|---|---|---|---|---|
| 1 | COMPONENT_IMPORT | Worker Investigation: Settings |  |  | [001_worker_investigation_settings.yaml](001_worker_investigation_settings.yaml) |
| 2 | MARKDOWN | Overview |  | Tab 1 | [002_overview.md](002_overview.md) |
| 3 | MARKDOWN | Section: settings |  | Tab 1 | [003_section_settings.md](003_section_settings.md) |
| 4 | CODE | Settings |  | Tab 1 | [004_settings.py](004_settings.py) |
| 5 | CODE | LLM helpers (proxy call, JSON insert, ledger, per-worker refresh) |  |  | [005_llm_helpers_proxy_call_json_insert_ledger_per_worker_refresh.py](005_llm_helpers_proxy_call_json_insert_ledger_per_worker_refresh.py) |
| 6 | MARKDOWN | Section: events |  | Tab 1 | [006_section_events.md](006_section_events.md) |
| 7 | CODE | Per-worker tables: EVENTS, RESP_SCOPE, WORKERS_ANALYSED |  |  | [007_per_worker_tables_events_resp_scope_workers_analysed.py](007_per_worker_tables_events_resp_scope_workers_analysed.py) |
| 8 | MARKDOWN | Section: signals |  | Tab 1 | [008_section_signals.md](008_section_signals.md) |
| 9 | CODE | Per-worker signal tables from the log |  |  | [009_per_worker_signal_tables_from_the_log.py](009_per_worker_signal_tables_from_the_log.py) |
| 10 | CODE | Per-worker timing tables: TIMING, SIG_TABAWAY, TIMELINE |  |  | [010_per_worker_timing_tables_timing_sig_tabaway_timeline.py](010_per_worker_timing_tables_timing_sig_tabaway_timeline.py) |
| 11 | MARKDOWN | Section: evidence tables |  | Tab 1 | [011_section_evidence_tables.md](011_section_evidence_tables.md) |
| 12 | CODE | ROOT_FIELD_TEXT |  |  | [012_root_field_text.py](012_root_field_text.py) |
| 13 | CODE | REVIEW_EVENTS |  |  | [013_review_events.py](013_review_events.py) |
| 14 | CODE | INSTRUCTION_CHANGES |  |  | [014_instruction_changes.py](014_instruction_changes.py) |
| 15 | CODE | DRAFT_GROWTH |  |  | [015_draft_growth.py](015_draft_growth.py) |
| 16 | MARKDOWN | Section: time |  | Tab 1 | [016_section_time.md](016_section_time.md) |
| 17 | CODE | Time reports against task windows: TIME_UNITS, TIME_STRETCHES |  |  | [017_time_reports_against_task_windows_time_units_time_stretches.py](017_time_reports_against_task_windows_time_units_time_stretches.py) |
| 18 | MARKDOWN | Section: template and rule text |  | Tab 1 | [018_section_template_and_rule_text.md](018_section_template_and_rule_text.md) |
| 19 | CODE | TEMPLATE_FIELDS |  |  | [019_template_fields.py](019_template_fields.py) |
| 20 | CODE | Rule text as of submission: RULE_TEXT_WATCH, RESPONSE_RULE_TEXT |  |  | [020_rule_text_as_of_submission_rule_text_watch_response_rule_tex.py](020_rule_text_as_of_submission_rule_text_watch_response_rule_tex.py) |
| 21 | MARKDOWN | Section: cache tables |  | Tab 1 | [021_section_cache_tables.md](021_section_cache_tables.md) |
| 22 | CODE | Cache tables, ledger and ACTIVE_CONFIG |  |  | [022_cache_tables_ledger_and_active_config.py](022_cache_tables_ledger_and_active_config.py) |
| 23 | MARKDOWN | Section: detector labels |  | Tab 1 | [023_section_detector_labels.md](023_section_detector_labels.md) |
| 24 | CODE | LLM detector field labels: DETECTOR_PROJECTS, DETECTOR_FIELDS |  |  | [024_llm_detector_field_labels_detector_projects_detector_fields.py](024_llm_detector_field_labels_detector_projects_detector_fields.py) |
| 25 | MARKDOWN | Section: field context |  | Tab 1 | [025_section_field_context.md](025_section_field_context.md) |
| 26 | CODE | Field context with Jev: purpose and AI rule per field (and ledger row) |  |  | [026_field_context_with_jev_purpose_and_ai_rule_per_field_and_led.py](026_field_context_with_jev_purpose_and_ai_rule_per_field_and_led.py) |
| 27 | MARKDOWN | Section: paste labels |  | Tab 1 | [027_section_paste_labels.md](027_section_paste_labels.md) |
| 28 | CODE | Label distinct (text, purpose) keys with Jev (and ledger row) |  |  | [028_label_distinct_text_purpose_keys_with_jev_and_ledger_row.py](028_label_distinct_text_purpose_keys_with_jev_and_ledger_row.py) |
| 29 | MARKDOWN | Section: views A |  | Tab 1 | [029_section_views_a.md](029_section_views_a.md) |
| 30 | CODE | VIEW PASTE_EVENTS_LABELLED |  |  | [030_view_paste_events_labelled.py](030_view_paste_events_labelled.py) |
| 31 | MARKDOWN | Section: leads |  | Tab 1 | [031_section_leads.md](031_section_leads.md) |
| 32 | CODE | PASTE_RETENTION |  |  | [032_paste_retention.py](032_paste_retention.py) |
| 33 | MARKDOWN | Section: conforms |  | Tab 1 | [033_section_conforms.md](033_section_conforms.md) |
| 34 | CODE | Leg (ii) conforms with Jev noul (and ledger row) |  |  | [034_leg_ii_conforms_with_jev_noul_and_ledger_row.py](034_leg_ii_conforms_with_jev_noul_and_ledger_row.py) |
| 35 | MARKDOWN | Section: views B |  | Tab 1 | [035_section_views_b.md](035_section_views_b.md) |
| 36 | CODE | Views: PASTE_LEADS, RESPONSE_SUMMARY, STATUS, FIELD_PURPOSE_ACTIVE, FIELD_RULES_ACTIVE |  |  | [036_views_paste_leads_response_summary_status_field_purpose_acti.py](036_views_paste_leads_response_summary_status_field_purpose_acti.py) |
| 37 | MARKDOWN | Section: request queue |  | Tab 1 | [037_section_request_queue.md](037_section_request_queue.md) |
| 38 | CODE | Request queue: finish |  | Tab 1 | [038_request_queue_finish.py](038_request_queue_finish.py) |
| 39 | MARKDOWN | Section: datadog |  |  | [039_section_datadog.md](039_section_datadog.md) |
| 40 | CODE | Datadog: replay tools (from the investigation skill) |  |  | [040_datadog_replay_tools_from_the_investigation_skill.py](040_datadog_replay_tools_from_the_investigation_skill.py) |
| 41 | CODE | Datadog: session data and replay tests |  |  | [041_datadog_session_data_and_replay_tests.py](041_datadog_session_data_and_replay_tests.py) |
| 42 | CODE | GATED_INPUTS (template derivation, from the investigation skill) |  |  | [042_gated_inputs_template_derivation_from_the_investigation_skil.py](042_gated_inputs_template_derivation_from_the_investigation_skil.py) |
| 43 | CODE | Billed time before the material was on screen (exposure) |  |  | [043_billed_time_before_the_material_was_on_screen_exposure.py](043_billed_time_before_the_material_was_on_screen_exposure.py) |
| 44 | CODE | EVIDENCE_T: table copy of the evidence view (last step) |  |  | [044_evidence_t_table_copy_of_the_evidence_view_last_step.py](044_evidence_t_table_copy_of_the_evidence_view_last_step.py) |
| 45 | MARKDOWN | Section: checks |  | Tab 1 | [045_section_checks.md](045_section_checks.md) |
| 46 | SQL | Check: table row counts | wi_df_check_table_row_counts |  | [046_check_table_row_counts.sql](046_check_table_row_counts.sql) |
| 47 | SQL | Check: schema exists | dataframe_1796165466109 |  | [047_check_schema_exists.sql](047_check_schema_exists.sql) |
| 48 | SQL | Check: EVENTS totals | dataframe_1796165507672 |  | [048_check_events_totals.sql](048_check_events_totals.sql) |
| 49 | SQL | Check: label distribution | wi_df_check_label_distribution |  | [049_check_label_distribution.sql](049_check_label_distribution.sql) |
| 50 | SQL | Check: signal key figures | dataframe_1796167599193 |  | [050_check_signal_key_figures.sql](050_check_signal_key_figures.sql) |
| 51 | SQL | Check: RESPONSE_SUMMARY totals | dataframe_1796167673746 |  | [051_check_response_summary_totals.sql](051_check_response_summary_totals.sql) |
| 52 | SQL | Check: RUN_LEDGER | wi_df_check_run_ledger |  | [052_check_run_ledger.sql](052_check_run_ledger.sql) |
| 53 | SQL | Check: STATUS | wi_df_check_status |  | [053_check_status.sql](053_check_status.sql) |
| 54 | SQL | Check: evidence tables and leads | wi_df_check_evidence_tables_and_leads |  | [054_check_evidence_tables_and_leads.sql](054_check_evidence_tables_and_leads.sql) |
| 55 | SQL | Check: stage 7 scope, rules, template, signals | wi_df_check_stage_7_scope_rules_template_signa |  | [055_check_stage_7_scope_rules_template_signals.sql](055_check_stage_7_scope_rules_template_signals.sql) |
