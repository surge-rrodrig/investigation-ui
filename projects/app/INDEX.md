# Worker Investigation: cells in notebook order

| # | Type | Label | Output | App tab | File |
|---|---|---|---|---|---|
| 1 | COMPONENT_IMPORT | Worker Investigation: Wording |  |  | [001_worker_investigation_wording.yaml](001_worker_investigation_wording.yaml) |
| 2 | COMPONENT_IMPORT | Worker Investigation: Settings |  |  | [002_worker_investigation_settings.yaml](002_worker_investigation_settings.yaml) |
| 3 | SQL | Top 10 workers by AI-detection average | top_workers |  | [003_top_10_workers_by_ai_detection_average.sql](003_top_10_workers_by_ai_detection_average.sql) |
| 4 | INPUT | Jump to worker | worker_pick | Overview | [004_jump_to_worker.yaml](004_jump_to_worker.yaml) |
| 5 | INPUT | Worker override (EUID or user ID) | worker_override | Overview | [005_worker_override_euid_or_user_id.yaml](005_worker_override_euid_or_user_id.yaml) |
| 6 | INPUT | Previous worker | nav_prev_btn | Overview | [006_previous_worker.yaml](006_previous_worker.yaml) |
| 7 | INPUT | Next worker | nav_next_btn | Overview | [007_next_worker.yaml](007_next_worker.yaml) |
| 8 | INPUT | Request analysis | wi_request_button | Overview | [008_request_analysis.yaml](008_request_analysis.yaml) |
| 9 | CODE | Review navigation state |  |  | [009_review_navigation_state.py](009_review_navigation_state.py) |
| 10 | CODE | Effective worker |  |  | [010_effective_worker.py](010_effective_worker.py) |
| 11 | CODE | Review navigation |  | Overview | [011_review_navigation.py](011_review_navigation.py) |
| 12 | CODE | LLM signals: refresh tick |  |  | [012_llm_signals_refresh_tick.py](012_llm_signals_refresh_tick.py) |
| 13 | SQL | Worker ids | wi_worker_ids |  | [013_worker_ids.sql](013_worker_ids.sql) |
| 14 | SQL | LLM signals: data version | wi_version_q |  | [014_llm_signals_data_version.sql](014_llm_signals_data_version.sql) |
| 15 | CODE | Worker ids and data version |  |  | [015_worker_ids_and_data_version.py](015_worker_ids_and_data_version.py) |
| 16 | CODE | LLM signals: data version key |  |  | [016_llm_signals_data_version_key.py](016_llm_signals_data_version_key.py) |
| 17 | SQL | Worker identity | worker_identity |  | [017_worker_identity.sql](017_worker_identity.sql) |
| 18 | CODE | Case header |  | Overview | [018_case_header.py](018_case_header.py) |
| 19 | SQL | LLM signals: verdict evidence | wi_verdict_evidence |  | [019_llm_signals_verdict_evidence.sql](019_llm_signals_verdict_evidence.sql) |
| 20 | SQL | Evidence summary: project owners | wi_evidence_owners |  | [020_evidence_summary_project_owners.sql](020_evidence_summary_project_owners.sql) |
| 21 | SQL | LLM signals: verdict scope | wi_verdict_scope |  | [021_llm_signals_verdict_scope.sql](021_llm_signals_verdict_scope.sql) |
| 22 | SQL | Writing style: pasted against typed | wi_style |  | [022_writing_style_pasted_against_typed.sql](022_writing_style_pasted_against_typed.sql) |
| 23 | SQL | Datadog: worker | wi_dd_worker |  | [023_datadog_worker.sql](023_datadog_worker.sql) |
| 24 | SQL | Datadog: page views per task | wi_dd_tasks |  | [024_datadog_page_views_per_task.sql](024_datadog_page_views_per_task.sql) |
| 25 | SQL | Datadog: recordings read | wi_dd_replay |  | [025_datadog_recordings_read.sql](025_datadog_recordings_read.sql) |
| 26 | SQL | Admin actions | admin_actions |  | [026_admin_actions.sql](026_admin_actions.sql) |
| 27 | SQL | Suspicious teams | suspicious_teams |  | [027_suspicious_teams.sql](027_suspicious_teams.sql) |
| 28 | CODE | LLM signals: verdict card |  | Overview | [028_llm_signals_verdict_card.py](028_llm_signals_verdict_card.py) |
| 29 | CODE | Session recordings (Datadog) |  | Overview | [029_session_recordings_datadog.py](029_session_recordings_datadog.py) |
| 30 | CODE | Admin actions list |  | Overview | [030_admin_actions_list.py](030_admin_actions_list.py) |
| 31 | CODE | Prior verdicts |  | Overview | [031_prior_verdicts.py](031_prior_verdicts.py) |
| 32 | CODE | Suspicious teams panel |  | Overview | [032_suspicious_teams_panel.py](032_suspicious_teams_panel.py) |
| 33 | SQL | Recent work | wi_work_base |  | [033_recent_work.sql](033_recent_work.sql) |
| 34 | SQL | Worker profile | worker_profile |  | [034_worker_profile.sql](034_worker_profile.sql) |
| 35 | SQL | Earnings summary | earnings_summary |  | [035_earnings_summary.sql](035_earnings_summary.sql) |
| 36 | SQL | Weekly claimed hours | weekly_work |  | [036_weekly_claimed_hours.sql](036_weekly_claimed_hours.sql) |
| 37 | SQL | Quality metrics | quality_metrics |  | [037_quality_metrics.sql](037_quality_metrics.sql) |
| 38 | SQL | Linked accounts | linked_candidates |  | [038_linked_accounts.sql](038_linked_accounts.sql) |
| 39 | SQL | IP lookups | worker_ips |  | [039_ip_lookups.sql](039_ip_lookups.sql) |
| 40 | SQL | Referrals | referrals |  | [040_referrals.sql](040_referrals.sql) |
| 41 | SQL | Platform flags | platform_flags |  | [041_platform_flags.sql](041_platform_flags.sql) |
| 42 | SQL | AI agent inputs | ai_agent_inputs |  | [042_ai_agent_inputs.sql](042_ai_agent_inputs.sql) |
| 43 | SQL | Untrusted input ratio | untrusted_input |  | [043_untrusted_input_ratio.sql](043_untrusted_input_ratio.sql) |
| 44 | SQL | Paste signals | paste_signals |  | [044_paste_signals.sql](044_paste_signals.sql) |
| 45 | SQL | AI detection scores | ai_scores |  | [045_ai_detection_scores.sql](045_ai_detection_scores.sql) |
| 46 | SQL | Detector score by project | project_scores |  | [046_detector_score_by_project.sql](046_detector_score_by_project.sql) |
| 47 | EXPLORE | Weekly claimed hours chart |  |  | [047_weekly_claimed_hours_chart.yaml](047_weekly_claimed_hours_chart.yaml) |
| 48 | SQL | Recent work: time reports | recent_time |  | [048_recent_work_time_reports.sql](048_recent_work_time_reports.sql) |
| 49 | INPUT | Timeline date range | date_range | Overview | [049_timeline_date_range.yaml](049_timeline_date_range.yaml) |
| 50 | CODE | Detector score by project panel |  | Overview | [050_detector_score_by_project_panel.py](050_detector_score_by_project_panel.py) |
| 51 | CODE | Timeline heading |  | Overview | [051_timeline_heading.py](051_timeline_heading.py) |
| 52 | CODE | Weekly claimed hours (flagged) |  | Overview | [052_weekly_claimed_hours_flagged.py](052_weekly_claimed_hours_flagged.py) |
| 53 | CODE | Linked accounts: ids |  |  | [053_linked_accounts_ids.py](053_linked_accounts_ids.py) |
| 54 | SQL | Linked accounts: standing | linked_standing |  | [054_linked_accounts_standing.sql](054_linked_accounts_standing.sql) |
| 55 | CODE | Linked accounts: combine |  |  | [055_linked_accounts_combine.py](055_linked_accounts_combine.py) |
| 56 | SQL | Case summary | case_summary |  | [056_case_summary.sql](056_case_summary.sql) |
| 57 | CODE | Overview tiles |  | Overview | [057_overview_tiles.py](057_overview_tiles.py) |
| 58 | CODE | Recent work and work in window |  |  | [058_recent_work_and_work_in_window.py](058_recent_work_and_work_in_window.py) |
| 59 | CODE | Recent work list |  | Overview | [059_recent_work_list.py](059_recent_work_list.py) |
| 60 | CODE | LLM signals: window options |  |  | [060_llm_signals_window_options.py](060_llm_signals_window_options.py) |
| 61 | INPUT | Review window | wi_request_window | Overview | [061_review_window.yaml](061_review_window.yaml) |
| 62 | CODE | LLM signals: request insert |  |  | [062_llm_signals_request_insert.py](062_llm_signals_request_insert.py) |
| 63 | SQL | LLM signals: request status data | wi_request_status |  | [063_llm_signals_request_status_data.sql](063_llm_signals_request_status_data.sql) |
| 64 | CODE | LLM signals: request status |  | Overview | [064_llm_signals_request_status.py](064_llm_signals_request_status.py) |
| 65 | CODE | LLM signals: request detail |  | Overview | [065_llm_signals_request_detail.py](065_llm_signals_request_detail.py) |
| 66 | CODE | LLM signals: review window label |  | Overview | [066_llm_signals_review_window_label.py](066_llm_signals_review_window_label.py) |
| 67 | CODE | LLM signals: next run label |  | Overview | [067_llm_signals_next_run_label.py](067_llm_signals_next_run_label.py) |
| 68 | CODE | Linked accounts panel |  | Overview | [068_linked_accounts_panel.py](068_linked_accounts_panel.py) |
| 69 | CODE | Case header: chips |  | Overview | [069_case_header_chips.py](069_case_header_chips.py) |
| 70 | CODE | Evidence summary |  | Overview | [070_evidence_summary.py](070_evidence_summary.py) |
| 71 | COMPONENT_IMPORT | Worker Time: Base |  |  | [071_worker_time_base.yaml](071_worker_time_base.yaml) |
| 72 | COMPONENT_IMPORT | Worker Time: Task Gantt |  |  | [072_worker_time_task_gantt.yaml](072_worker_time_task_gantt.yaml) |
| 73 | COMPONENT_IMPORT | Worker Time: No-Sleep Detection |  |  | [073_worker_time_no_sleep_detection.yaml](073_worker_time_no_sleep_detection.yaml) |
| 74 | CODE | Work intensity |  |  | [074_work_intensity.py](074_work_intensity.py) |
| 75 | CODE | Claimed time card |  | Overview | [075_claimed_time_card.py](075_claimed_time_card.py) |
