-- Cell 55: Case summary
-- type SQL, cellId 01a22cad-2b5d-7603-991a-fc7f9ee32207
-- output case_summary

select
  (select count(*) from linked_accounts) as linked_accounts,
  (select max(value) from quality_metrics where type_code = 28) as ai_detection_avg,
  (select max(value) from quality_metrics where type_code = 29) as ai_detection_z,
  (select max(value) from quality_metrics where type_code = 30) as ai_detection_count
