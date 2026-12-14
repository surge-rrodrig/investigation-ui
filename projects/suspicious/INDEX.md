# Suspicious Workers Investigation: cells in notebook order

| # | Type | Label | Output | App tab | File |
|---|---|---|---|---|---|
| 1 | COMPONENT_IMPORT | Worker Investigation: Wording |  |  | [001_worker_investigation_wording.yaml](001_worker_investigation_wording.yaml) |
| 2 | COMPONENT_IMPORT | Worker Investigation: Settings |  |  | [002_worker_investigation_settings.yaml](002_worker_investigation_settings.yaml) |
| 3 | INPUT | Worker IDs (EUIDs or user IDs, separated by spaces, commas or new lines). To get back to the default list, clear the IDs and click "Refresh" | sw_ids_text | Overview | [003_worker_ids_euids_or_user_ids_separated_by_spaces_commas_or_n.yaml](003_worker_ids_euids_or_user_ids_separated_by_spaces_commas_or_n.yaml) |
| 4 | CODE | Page position state |  |  | [004_page_position_state.py](004_page_position_state.py) |
| 5 | CODE | Typed worker IDs and dropdown options |  |  | [005_typed_worker_ids_and_dropdown_options.py](005_typed_worker_ids_and_dropdown_options.py) |
| 6 | INPUT | Review window | sw_window | Overview | [006_review_window.yaml](006_review_window.yaml) |
| 7 | INPUT | Request analysis | sw_request_btn | Overview | [007_request_analysis.yaml](007_request_analysis.yaml) |
| 8 | INPUT | Refresh | sw_refresh_btn | Overview | [008_refresh.yaml](008_refresh.yaml) |
| 9 | INPUT | Workers per page | sw_page_size | Overview | [009_workers_per_page.yaml](009_workers_per_page.yaml) |
| 10 | SQL | Worker list | sw_list_q |  | [010_worker_list.sql](010_worker_list.sql) |
| 11 | CODE | Worker list: order and pages |  |  | [011_worker_list_order_and_pages.py](011_worker_list_order_and_pages.py) |
| 12 | INPUT | Previous page (top) | sw_prev_top | Overview | [012_previous_page_top.yaml](012_previous_page_top.yaml) |
| 13 | INPUT | Next page (top) | sw_next_top | Overview | [013_next_page_top.yaml](013_next_page_top.yaml) |
| 14 | INPUT | Previous page (bottom) | sw_prev_bottom | Overview | [014_previous_page_bottom.yaml](014_previous_page_bottom.yaml) |
| 15 | INPUT | Next page (bottom) | sw_next_bottom | Overview | [015_next_page_bottom.yaml](015_next_page_bottom.yaml) |
| 16 | CODE | Worker list: this page |  |  | [016_worker_list_this_page.py](016_worker_list_this_page.py) |
| 17 | CODE | Request analysis: write the requests |  |  | [017_request_analysis_write_the_requests.py](017_request_analysis_write_the_requests.py) |
| 18 | SQL | Request status | sw_status_q |  | [018_request_status.sql](018_request_status.sql) |
| 19 | SQL | Data version | sw_version_q |  | [019_data_version.sql](019_data_version.sql) |
| 20 | CODE | Data version key |  |  | [020_data_version_key.py](020_data_version_key.py) |
| 21 | SQL | Worker identity | sw_identity |  | [021_worker_identity.sql](021_worker_identity.sql) |
| 22 | SQL | AI detection scores | sw_ai_scores |  | [022_ai_detection_scores.sql](022_ai_detection_scores.sql) |
| 23 | SQL | Detector score by project | sw_project_scores |  | [023_detector_score_by_project.sql](023_detector_score_by_project.sql) |
| 24 | SQL | Admin actions | sw_admin_actions |  | [024_admin_actions.sql](024_admin_actions.sql) |
| 25 | SQL | Suspicious teams | sw_teams |  | [025_suspicious_teams.sql](025_suspicious_teams.sql) |
| 26 | SQL | Platform flags | sw_platform_flags |  | [026_platform_flags.sql](026_platform_flags.sql) |
| 27 | SQL | AI agent inputs | sw_agent_inputs |  | [027_ai_agent_inputs.sql](027_ai_agent_inputs.sql) |
| 28 | SQL | Untrusted input and paste signals | sw_input_ratios |  | [028_untrusted_input_and_paste_signals.sql](028_untrusted_input_and_paste_signals.sql) |
| 29 | SQL | Pending earnings and last work | sw_activity |  | [029_pending_earnings_and_last_work.sql](029_pending_earnings_and_last_work.sql) |
| 30 | SQL | Recent work | sw_recent_work_q |  | [030_recent_work.sql](030_recent_work.sql) |
| 31 | SQL | Recent work: time reports | sw_recent_time |  | [031_recent_work_time_reports.sql](031_recent_work_time_reports.sql) |
| 32 | SQL | Analysis: evidence | sw_evidence |  | [032_analysis_evidence.sql](032_analysis_evidence.sql) |
| 33 | SQL | Evidence summary: project owners | sw_owners |  | [033_evidence_summary_project_owners.sql](033_evidence_summary_project_owners.sql) |
| 34 | SQL | Datadog: worker | sw_dd_worker |  | [034_datadog_worker.sql](034_datadog_worker.sql) |
| 35 | SQL | Datadog: recordings read | sw_dd_replay |  | [035_datadog_recordings_read.sql](035_datadog_recordings_read.sql) |
| 36 | SQL | Analysis: scope | sw_scope |  | [036_analysis_scope.sql](036_analysis_scope.sql) |
| 37 | SQL | Analysis: writing style | sw_style |  | [037_analysis_writing_style.sql](037_analysis_writing_style.sql) |
| 38 | SQL | Analysis: recordings | sw_dd_tasks |  | [038_analysis_recordings.sql](038_analysis_recordings.sql) |
| 39 | CODE | Cards: identity and chips |  |  | [039_cards_identity_and_chips.py](039_cards_identity_and_chips.py) |
| 40 | CODE | Cards: prior verdicts |  |  | [040_cards_prior_verdicts.py](040_cards_prior_verdicts.py) |
| 41 | CODE | Cards: analysis and detector score by project |  |  | [041_cards_analysis_and_detector_score_by_project.py](041_cards_analysis_and_detector_score_by_project.py) |
| 42 | CODE | Cards: key numbers |  |  | [042_cards_key_numbers.py](042_cards_key_numbers.py) |
| 43 | CODE | Cards: recent work |  |  | [043_cards_recent_work.py](043_cards_recent_work.py) |
| 44 | CODE | Cards: evidence summary |  |  | [044_cards_evidence_summary.py](044_cards_evidence_summary.py) |
| 45 | CODE | Worker list: the page |  | Overview | [045_worker_list_the_page.py](045_worker_list_the_page.py) |
