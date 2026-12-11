# Worker Investigation: cells in notebook order

| # | Type | Label | Output | App tab | File |
|---|---|---|---|---|---|
| 1 | COMPONENT_IMPORT | Worker Investigation: Wording |  |  | [001_worker_investigation_wording.yaml](001_worker_investigation_wording.yaml) |
| 2 | SQL | Top 10 workers by AI-detection average | top_workers |  | [002_top_10_workers_by_ai_detection_average.sql](002_top_10_workers_by_ai_detection_average.sql) |
| 3 | INPUT | Jump to worker | worker_pick | Overview | [003_jump_to_worker.yaml](003_jump_to_worker.yaml) |
| 4 | INPUT | Worker override (EUID or user ID) | worker_override | Overview | [004_worker_override_euid_or_user_id.yaml](004_worker_override_euid_or_user_id.yaml) |
| 5 | INPUT | Previous worker | nav_prev_btn | Overview | [005_previous_worker.yaml](005_previous_worker.yaml) |
| 6 | INPUT | Next worker | nav_next_btn | Overview | [006_next_worker.yaml](006_next_worker.yaml) |
| 7 | INPUT | Request analysis | wi_request_button | Overview | [007_request_analysis.yaml](007_request_analysis.yaml) |
| 8 | CODE | Review navigation state |  |  | [008_review_navigation_state.py](008_review_navigation_state.py) |
| 9 | CODE | Effective worker |  |  | [009_effective_worker.py](009_effective_worker.py) |
| 10 | CODE | Review navigation |  | Overview | [010_review_navigation.py](010_review_navigation.py) |
| 11 | CODE | LLM signals: refresh tick |  |  | [011_llm_signals_refresh_tick.py](011_llm_signals_refresh_tick.py) |
| 12 | SQL | Worker ids | wi_worker_ids |  | [012_worker_ids.sql](012_worker_ids.sql) |
| 13 | SQL | LLM signals: data version | wi_version_q |  | [013_llm_signals_data_version.sql](013_llm_signals_data_version.sql) |
| 14 | CODE | Worker ids and data version |  |  | [014_worker_ids_and_data_version.py](014_worker_ids_and_data_version.py) |
| 15 | CODE | LLM signals: data version key |  |  | [015_llm_signals_data_version_key.py](015_llm_signals_data_version_key.py) |
| 16 | SQL | Worker identity | worker_identity |  | [016_worker_identity.sql](016_worker_identity.sql) |
| 17 | CODE | Case header |  | Overview | [017_case_header.py](017_case_header.py) |
| 18 | SQL | LLM signals: verdict evidence | wi_verdict_evidence |  | [018_llm_signals_verdict_evidence.sql](018_llm_signals_verdict_evidence.sql) |
| 19 | SQL | Evidence summary: project owners | wi_evidence_owners |  | [019_evidence_summary_project_owners.sql](019_evidence_summary_project_owners.sql) |
| 20 | SQL | LLM signals: verdict scope | wi_verdict_scope |  | [020_llm_signals_verdict_scope.sql](020_llm_signals_verdict_scope.sql) |
| 21 | SQL | Writing style: pasted against typed | wi_style |  | [021_writing_style_pasted_against_typed.sql](021_writing_style_pasted_against_typed.sql) |
| 22 | SQL | Datadog: worker | wi_dd_worker |  | [022_datadog_worker.sql](022_datadog_worker.sql) |
| 23 | SQL | Datadog: page views per task | wi_dd_tasks |  | [023_datadog_page_views_per_task.sql](023_datadog_page_views_per_task.sql) |
| 24 | SQL | Datadog: recordings read | wi_dd_replay |  | [024_datadog_recordings_read.sql](024_datadog_recordings_read.sql) |
| 25 | SQL | Admin actions | admin_actions |  | [025_admin_actions.sql](025_admin_actions.sql) |
| 26 | SQL | Suspicious teams | suspicious_teams |  | [026_suspicious_teams.sql](026_suspicious_teams.sql) |
| 27 | CODE | LLM signals: verdict card |  | Overview | [027_llm_signals_verdict_card.py](027_llm_signals_verdict_card.py) |
| 28 | CODE | Session recordings (Datadog) |  | Overview | [028_session_recordings_datadog.py](028_session_recordings_datadog.py) |
| 29 | CODE | Admin actions list |  | Overview | [029_admin_actions_list.py](029_admin_actions_list.py) |
| 30 | CODE | Prior verdicts |  | Overview | [030_prior_verdicts.py](030_prior_verdicts.py) |
| 31 | CODE | Suspicious teams panel |  | Overview | [031_suspicious_teams_panel.py](031_suspicious_teams_panel.py) |
| 32 | SQL | Recent work | wi_work_base |  | [032_recent_work.sql](032_recent_work.sql) |
| 33 | SQL | Worker profile | worker_profile |  | [033_worker_profile.sql](033_worker_profile.sql) |
| 34 | SQL | Earnings summary | earnings_summary |  | [034_earnings_summary.sql](034_earnings_summary.sql) |
| 35 | SQL | Weekly claimed hours | weekly_work |  | [035_weekly_claimed_hours.sql](035_weekly_claimed_hours.sql) |
| 36 | SQL | Quality metrics | quality_metrics |  | [036_quality_metrics.sql](036_quality_metrics.sql) |
| 37 | SQL | Linked accounts | linked_candidates |  | [037_linked_accounts.sql](037_linked_accounts.sql) |
| 38 | SQL | IP lookups | worker_ips |  | [038_ip_lookups.sql](038_ip_lookups.sql) |
| 39 | SQL | Referrals | referrals |  | [039_referrals.sql](039_referrals.sql) |
| 40 | SQL | Platform flags | platform_flags |  | [040_platform_flags.sql](040_platform_flags.sql) |
| 41 | SQL | AI agent inputs | ai_agent_inputs |  | [041_ai_agent_inputs.sql](041_ai_agent_inputs.sql) |
| 42 | SQL | Untrusted input ratio | untrusted_input |  | [042_untrusted_input_ratio.sql](042_untrusted_input_ratio.sql) |
| 43 | SQL | Paste signals | paste_signals |  | [043_paste_signals.sql](043_paste_signals.sql) |
| 44 | SQL | AI detection scores | ai_scores |  | [044_ai_detection_scores.sql](044_ai_detection_scores.sql) |
| 45 | SQL | Detector score by project | project_scores |  | [045_detector_score_by_project.sql](045_detector_score_by_project.sql) |
| 46 | EXPLORE | Weekly claimed hours chart |  |  | [046_weekly_claimed_hours_chart.yaml](046_weekly_claimed_hours_chart.yaml) |
| 47 | SQL | Recent work: time reports | recent_time |  | [047_recent_work_time_reports.sql](047_recent_work_time_reports.sql) |
| 48 | INPUT | Timeline date range | date_range | Overview | [048_timeline_date_range.yaml](048_timeline_date_range.yaml) |
| 49 | CODE | Detector score by project panel |  | Overview | [049_detector_score_by_project_panel.py](049_detector_score_by_project_panel.py) |
| 50 | CODE | Timeline heading |  | Overview | [050_timeline_heading.py](050_timeline_heading.py) |
| 51 | CODE | Weekly claimed hours (flagged) |  | Overview | [051_weekly_claimed_hours_flagged.py](051_weekly_claimed_hours_flagged.py) |
| 52 | CODE | Linked accounts: ids |  |  | [052_linked_accounts_ids.py](052_linked_accounts_ids.py) |
| 53 | SQL | Linked accounts: standing | linked_standing |  | [053_linked_accounts_standing.sql](053_linked_accounts_standing.sql) |
| 54 | CODE | Linked accounts: combine |  |  | [054_linked_accounts_combine.py](054_linked_accounts_combine.py) |
| 55 | SQL | Case summary | case_summary |  | [055_case_summary.sql](055_case_summary.sql) |
| 56 | CODE | Overview tiles |  | Overview | [056_overview_tiles.py](056_overview_tiles.py) |
| 57 | CODE | Recent work and work in window |  |  | [057_recent_work_and_work_in_window.py](057_recent_work_and_work_in_window.py) |
| 58 | CODE | Recent work list |  | Overview | [058_recent_work_list.py](058_recent_work_list.py) |
| 59 | CODE | LLM signals: window options |  |  | [059_llm_signals_window_options.py](059_llm_signals_window_options.py) |
| 60 | INPUT | Review window | wi_request_window | Overview | [060_review_window.yaml](060_review_window.yaml) |
| 61 | CODE | LLM signals: request insert |  |  | [061_llm_signals_request_insert.py](061_llm_signals_request_insert.py) |
| 62 | SQL | LLM signals: request status data | wi_request_status |  | [062_llm_signals_request_status_data.sql](062_llm_signals_request_status_data.sql) |
| 63 | CODE | LLM signals: request status |  | Overview | [063_llm_signals_request_status.py](063_llm_signals_request_status.py) |
| 64 | CODE | LLM signals: request detail |  | Overview | [064_llm_signals_request_detail.py](064_llm_signals_request_detail.py) |
| 65 | CODE | LLM signals: review window label |  | Overview | [065_llm_signals_review_window_label.py](065_llm_signals_review_window_label.py) |
| 66 | CODE | LLM signals: next run label |  | Overview | [066_llm_signals_next_run_label.py](066_llm_signals_next_run_label.py) |
| 67 | CODE | Linked accounts panel |  | Overview | [067_linked_accounts_panel.py](067_linked_accounts_panel.py) |
| 68 | CODE | Case header: chips |  | Overview | [068_case_header_chips.py](068_case_header_chips.py) |
| 69 | CODE | Evidence summary |  | Overview | [069_evidence_summary.py](069_evidence_summary.py) |
| 70 | COMPONENT_IMPORT | Worker Time: Base |  |  | [070_worker_time_base.yaml](070_worker_time_base.yaml) |
| 71 | COMPONENT_IMPORT | Worker Time: Task Gantt |  |  | [071_worker_time_task_gantt.yaml](071_worker_time_task_gantt.yaml) |
| 72 | COMPONENT_IMPORT | Worker Time: No-Sleep Detection |  |  | [072_worker_time_no_sleep_detection.yaml](072_worker_time_no_sleep_detection.yaml) |
| 73 | CODE | Work intensity |  |  | [073_work_intensity.py](073_work_intensity.py) |
| 74 | CODE | Claimed time card |  | Overview | [074_claimed_time_card.py](074_claimed_time_card.py) |
