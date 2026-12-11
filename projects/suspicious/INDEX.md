# Suspicious Workers Investigation: cells in notebook order

| # | Type | Label | Output | App tab | File |
|---|---|---|---|---|---|
| 1 | COMPONENT_IMPORT | Worker Investigation: Wording |  |  | [001_worker_investigation_wording.yaml](001_worker_investigation_wording.yaml) |
| 2 | INPUT | Worker IDs (EUIDs or user IDs, separated by spaces, commas or new lines). To get back to the default list, clear the IDs and click "Refresh" | sw_ids_text | Overview | [002_worker_ids_euids_or_user_ids_separated_by_spaces_commas_or_n.yaml](002_worker_ids_euids_or_user_ids_separated_by_spaces_commas_or_n.yaml) |
| 3 | CODE | Page position state |  |  | [003_page_position_state.py](003_page_position_state.py) |
| 4 | CODE | Typed worker IDs and dropdown options |  |  | [004_typed_worker_ids_and_dropdown_options.py](004_typed_worker_ids_and_dropdown_options.py) |
| 5 | INPUT | Review window | sw_window | Overview | [005_review_window.yaml](005_review_window.yaml) |
| 6 | INPUT | Request analysis | sw_request_btn | Overview | [006_request_analysis.yaml](006_request_analysis.yaml) |
| 7 | INPUT | Refresh | sw_refresh_btn | Overview | [007_refresh.yaml](007_refresh.yaml) |
| 8 | INPUT | Workers per page | sw_page_size | Overview | [008_workers_per_page.yaml](008_workers_per_page.yaml) |
| 9 | SQL | Worker list | sw_list_q |  | [009_worker_list.sql](009_worker_list.sql) |
| 10 | CODE | Worker list: order and pages |  |  | [010_worker_list_order_and_pages.py](010_worker_list_order_and_pages.py) |
| 11 | INPUT | Previous page (top) | sw_prev_top | Overview | [011_previous_page_top.yaml](011_previous_page_top.yaml) |
| 12 | INPUT | Next page (top) | sw_next_top | Overview | [012_next_page_top.yaml](012_next_page_top.yaml) |
| 13 | INPUT | Previous page (bottom) | sw_prev_bottom | Overview | [013_previous_page_bottom.yaml](013_previous_page_bottom.yaml) |
| 14 | INPUT | Next page (bottom) | sw_next_bottom | Overview | [014_next_page_bottom.yaml](014_next_page_bottom.yaml) |
| 15 | CODE | Worker list: this page |  |  | [015_worker_list_this_page.py](015_worker_list_this_page.py) |
| 16 | CODE | Request analysis: write the requests |  |  | [016_request_analysis_write_the_requests.py](016_request_analysis_write_the_requests.py) |
| 17 | SQL | Request status | sw_status_q |  | [017_request_status.sql](017_request_status.sql) |
| 18 | SQL | Data version | sw_version_q |  | [018_data_version.sql](018_data_version.sql) |
| 19 | CODE | Data version key |  |  | [019_data_version_key.py](019_data_version_key.py) |
| 20 | SQL | Worker identity | sw_identity |  | [020_worker_identity.sql](020_worker_identity.sql) |
| 21 | SQL | AI detection scores | sw_ai_scores |  | [021_ai_detection_scores.sql](021_ai_detection_scores.sql) |
| 22 | SQL | Detector score by project | sw_project_scores |  | [022_detector_score_by_project.sql](022_detector_score_by_project.sql) |
| 23 | SQL | Admin actions | sw_admin_actions |  | [023_admin_actions.sql](023_admin_actions.sql) |
| 24 | SQL | Suspicious teams | sw_teams |  | [024_suspicious_teams.sql](024_suspicious_teams.sql) |
| 25 | SQL | Platform flags | sw_platform_flags |  | [025_platform_flags.sql](025_platform_flags.sql) |
| 26 | SQL | AI agent inputs | sw_agent_inputs |  | [026_ai_agent_inputs.sql](026_ai_agent_inputs.sql) |
| 27 | SQL | Untrusted input and paste signals | sw_input_ratios |  | [027_untrusted_input_and_paste_signals.sql](027_untrusted_input_and_paste_signals.sql) |
| 28 | SQL | Pending earnings and last work | sw_activity |  | [028_pending_earnings_and_last_work.sql](028_pending_earnings_and_last_work.sql) |
| 29 | SQL | Recent work | sw_recent_work_q |  | [029_recent_work.sql](029_recent_work.sql) |
| 30 | SQL | Recent work: time reports | sw_recent_time |  | [030_recent_work_time_reports.sql](030_recent_work_time_reports.sql) |
| 31 | SQL | Analysis: evidence | sw_evidence |  | [031_analysis_evidence.sql](031_analysis_evidence.sql) |
| 32 | SQL | Evidence summary: project owners | sw_owners |  | [032_evidence_summary_project_owners.sql](032_evidence_summary_project_owners.sql) |
| 33 | SQL | Datadog: worker | sw_dd_worker |  | [033_datadog_worker.sql](033_datadog_worker.sql) |
| 34 | SQL | Datadog: recordings read | sw_dd_replay |  | [034_datadog_recordings_read.sql](034_datadog_recordings_read.sql) |
| 35 | SQL | Analysis: scope | sw_scope |  | [035_analysis_scope.sql](035_analysis_scope.sql) |
| 36 | SQL | Analysis: writing style | sw_style |  | [036_analysis_writing_style.sql](036_analysis_writing_style.sql) |
| 37 | SQL | Analysis: recordings | sw_dd_tasks |  | [037_analysis_recordings.sql](037_analysis_recordings.sql) |
| 38 | CODE | Cards: identity and chips |  |  | [038_cards_identity_and_chips.py](038_cards_identity_and_chips.py) |
| 39 | CODE | Cards: prior verdicts |  |  | [039_cards_prior_verdicts.py](039_cards_prior_verdicts.py) |
| 40 | CODE | Cards: analysis and detector score by project |  |  | [040_cards_analysis_and_detector_score_by_project.py](040_cards_analysis_and_detector_score_by_project.py) |
| 41 | CODE | Cards: key numbers |  |  | [041_cards_key_numbers.py](041_cards_key_numbers.py) |
| 42 | CODE | Cards: recent work |  |  | [042_cards_recent_work.py](042_cards_recent_work.py) |
| 43 | CODE | Cards: evidence summary |  |  | [043_cards_evidence_summary.py](043_cards_evidence_summary.py) |
| 44 | CODE | Worker list: the page |  | Overview | [044_worker_list_the_page.py](044_worker_list_the_page.py) |
