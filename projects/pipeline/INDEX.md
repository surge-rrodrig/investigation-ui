# Worker Investigation – pipeline (private): cells in notebook order

| # | Type | Label | Output | App tab | File |
|---|---|---|---|---|---|
| 1 | MARKDOWN | Overview |  | Tab 1 | [001_overview.md](001_overview.md) |
| 2 | MARKDOWN | Section: settings |  | Tab 1 | [002_section_settings.md](002_section_settings.md) |
| 3 | CODE | Settings |  | Tab 1 | [003_settings.py](003_settings.py) |
| 4 | CODE | LLM helpers (proxy call, JSON insert, ledger, per-worker refresh) |  |  | [004_llm_helpers_proxy_call_json_insert_ledger_per_worker_refresh.py](004_llm_helpers_proxy_call_json_insert_ledger_per_worker_refresh.py) |
| 5 | MARKDOWN | Section: events |  | Tab 1 | [005_section_events.md](005_section_events.md) |
| 6 | CODE | Per-worker tables: EVENTS, RESP_SCOPE, WORKERS_ANALYSED |  |  | [006_per_worker_tables_events_resp_scope_workers_analysed.py](006_per_worker_tables_events_resp_scope_workers_analysed.py) |
| 7 | MARKDOWN | Section: signals |  | Tab 1 | [007_section_signals.md](007_section_signals.md) |
| 8 | CODE | Per-worker signal tables from the log |  |  | [008_per_worker_signal_tables_from_the_log.py](008_per_worker_signal_tables_from_the_log.py) |
| 9 | CODE | Per-worker timing tables: TIMING, SIG_TABAWAY, TIMELINE |  |  | [009_per_worker_timing_tables_timing_sig_tabaway_timeline.py](009_per_worker_timing_tables_timing_sig_tabaway_timeline.py) |
| 10 | MARKDOWN | Section: evidence tables |  | Tab 1 | [010_section_evidence_tables.md](010_section_evidence_tables.md) |
| 11 | CODE | ROOT_FIELD_TEXT |  |  | [011_root_field_text.py](011_root_field_text.py) |
| 12 | CODE | REVIEW_EVENTS |  |  | [012_review_events.py](012_review_events.py) |
| 13 | CODE | INSTRUCTION_CHANGES |  |  | [013_instruction_changes.py](013_instruction_changes.py) |
| 14 | CODE | DRAFT_GROWTH |  |  | [014_draft_growth.py](014_draft_growth.py) |
| 15 | MARKDOWN | Section: time |  | Tab 1 | [015_section_time.md](015_section_time.md) |
| 16 | CODE | Time reports against task windows: TIME_UNITS, TIME_STRETCHES |  |  | [016_time_reports_against_task_windows_time_units_time_stretches.py](016_time_reports_against_task_windows_time_units_time_stretches.py) |
| 17 | MARKDOWN | Section: template and rule text |  | Tab 1 | [017_section_template_and_rule_text.md](017_section_template_and_rule_text.md) |
| 18 | CODE | TEMPLATE_FIELDS |  |  | [018_template_fields.py](018_template_fields.py) |
| 19 | CODE | Rule text as of submission: RULE_TEXT_WATCH, RESPONSE_RULE_TEXT |  |  | [019_rule_text_as_of_submission_rule_text_watch_response_rule_tex.py](019_rule_text_as_of_submission_rule_text_watch_response_rule_tex.py) |
| 20 | MARKDOWN | Section: cache tables |  | Tab 1 | [020_section_cache_tables.md](020_section_cache_tables.md) |
| 21 | CODE | Cache tables, ledger and ACTIVE_CONFIG |  |  | [021_cache_tables_ledger_and_active_config.py](021_cache_tables_ledger_and_active_config.py) |
| 22 | MARKDOWN | Section: detector labels |  | Tab 1 | [022_section_detector_labels.md](022_section_detector_labels.md) |
| 23 | CODE | LLM detector field labels: DETECTOR_PROJECTS, DETECTOR_FIELDS |  |  | [023_llm_detector_field_labels_detector_projects_detector_fields.py](023_llm_detector_field_labels_detector_projects_detector_fields.py) |
| 24 | MARKDOWN | Section: field context |  | Tab 1 | [024_section_field_context.md](024_section_field_context.md) |
| 25 | CODE | Field context with Jev: purpose and AI rule per field (and ledger row) |  |  | [025_field_context_with_jev_purpose_and_ai_rule_per_field_and_led.py](025_field_context_with_jev_purpose_and_ai_rule_per_field_and_led.py) |
| 26 | MARKDOWN | Section: paste labels |  | Tab 1 | [026_section_paste_labels.md](026_section_paste_labels.md) |
| 27 | CODE | Label distinct (text, purpose) keys with Jev (and ledger row) |  |  | [027_label_distinct_text_purpose_keys_with_jev_and_ledger_row.py](027_label_distinct_text_purpose_keys_with_jev_and_ledger_row.py) |
| 28 | MARKDOWN | Section: views A |  | Tab 1 | [028_section_views_a.md](028_section_views_a.md) |
| 29 | CODE | VIEW PASTE_EVENTS_LABELLED |  |  | [029_view_paste_events_labelled.py](029_view_paste_events_labelled.py) |
| 30 | MARKDOWN | Section: leads |  | Tab 1 | [030_section_leads.md](030_section_leads.md) |
| 31 | CODE | PASTE_RETENTION |  |  | [031_paste_retention.py](031_paste_retention.py) |
| 32 | MARKDOWN | Section: conforms |  | Tab 1 | [032_section_conforms.md](032_section_conforms.md) |
| 33 | CODE | Leg (ii) conforms with Jev noul (and ledger row) |  |  | [033_leg_ii_conforms_with_jev_noul_and_ledger_row.py](033_leg_ii_conforms_with_jev_noul_and_ledger_row.py) |
| 34 | MARKDOWN | Section: views B |  | Tab 1 | [034_section_views_b.md](034_section_views_b.md) |
| 35 | CODE | Views: PASTE_LEADS, RESPONSE_SUMMARY, STATUS, FIELD_PURPOSE_ACTIVE, FIELD_RULES_ACTIVE |  |  | [035_views_paste_leads_response_summary_status_field_purpose_acti.py](035_views_paste_leads_response_summary_status_field_purpose_acti.py) |
| 36 | MARKDOWN | Section: request queue |  | Tab 1 | [036_section_request_queue.md](036_section_request_queue.md) |
| 37 | CODE | Request queue: finish |  | Tab 1 | [037_request_queue_finish.py](037_request_queue_finish.py) |
| 38 | MARKDOWN | Section: datadog |  |  | [038_section_datadog.md](038_section_datadog.md) |
| 39 | CODE | Datadog: replay tools (from the investigation skill) |  |  | [039_datadog_replay_tools_from_the_investigation_skill.py](039_datadog_replay_tools_from_the_investigation_skill.py) |
| 40 | CODE | Datadog: session data and replay tests |  |  | [040_datadog_session_data_and_replay_tests.py](040_datadog_session_data_and_replay_tests.py) |
| 41 | CODE | GATED_INPUTS (template derivation, from the investigation skill) |  |  | [041_gated_inputs_template_derivation_from_the_investigation_skil.py](041_gated_inputs_template_derivation_from_the_investigation_skil.py) |
| 42 | CODE | Billed time before the material was on screen (exposure) |  |  | [042_billed_time_before_the_material_was_on_screen_exposure.py](042_billed_time_before_the_material_was_on_screen_exposure.py) |
| 43 | CODE | EVIDENCE_T: table copy of the evidence view (last step) |  |  | [043_evidence_t_table_copy_of_the_evidence_view_last_step.py](043_evidence_t_table_copy_of_the_evidence_view_last_step.py) |
| 44 | MARKDOWN | Section: checks |  | Tab 1 | [044_section_checks.md](044_section_checks.md) |
| 45 | SQL | Check: table row counts | wi_df_check_table_row_counts |  | [045_check_table_row_counts.sql](045_check_table_row_counts.sql) |
| 46 | SQL | Check: schema exists | dataframe_1796165466109 |  | [046_check_schema_exists.sql](046_check_schema_exists.sql) |
| 47 | SQL | Check: EVENTS totals | dataframe_1796165507672 |  | [047_check_events_totals.sql](047_check_events_totals.sql) |
| 48 | SQL | Check: label distribution | wi_df_check_label_distribution |  | [048_check_label_distribution.sql](048_check_label_distribution.sql) |
| 49 | SQL | Check: signal key figures | dataframe_1796167599193 |  | [049_check_signal_key_figures.sql](049_check_signal_key_figures.sql) |
| 50 | SQL | Check: RESPONSE_SUMMARY totals | dataframe_1796167673746 |  | [050_check_response_summary_totals.sql](050_check_response_summary_totals.sql) |
| 51 | SQL | Check: RUN_LEDGER | wi_df_check_run_ledger |  | [051_check_run_ledger.sql](051_check_run_ledger.sql) |
| 52 | SQL | Check: STATUS | wi_df_check_status |  | [052_check_status.sql](052_check_status.sql) |
| 53 | SQL | Check: evidence tables and leads | wi_df_check_evidence_tables_and_leads |  | [053_check_evidence_tables_and_leads.sql](053_check_evidence_tables_and_leads.sql) |
| 54 | SQL | Check: stage 7 scope, rules, template, signals | wi_df_check_stage_7_scope_rules_template_signa |  | [054_check_stage_7_scope_rules_template_signals.sql](054_check_stage_7_scope_rules_template_signals.sql) |
