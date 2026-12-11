# Cell 12: REVIEW_EVENTS
# type CODE, cellId 86e40aa3-e67e-4fe1-9ca8-1c3bedb0f5e4

if WI_IDLE:
    print('idle run (no pending request): cell skipped')
else:
    _wi_dep_wi_done_review = wi_done_root  # runs after the previous step (Hex may otherwise reorder independent cells)
    # REVIEW_EVENTS: reviewer verdicts and rejections about the worker, per version in the response's EDIT_OF_ID chain, plus work_reviews (human/LLM review and detection kinds)
    # joined on every version (detection scores sit on the worker's original version). Customer/platform cancellations ("Canceled via external API") are excluded.
    WI_SQL_REVIEW = WI_SQL_CHAIN + """,
nodes AS (SELECT c.CUR_ID, c.NODE_ID, c.DEPTH, (c.PREV_ID IS NULL) AS IS_ROOT, (c.NODE_ID = c.CUR_ID) AS IS_CURRENT FROM chain c),
cancelled AS (
  SELECT DISTINCT n.CUR_ID FROM nodes n JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASK_RESPONSES t ON t.ID = n.NODE_ID AND t.CREATED_AT >= DATEADD('day', -96, CURRENT_TIMESTAMP())
  WHERE COALESCE(t.STATUS_CHANGE_REASON, '') ILIKE 'Canceled via external API%'
)
SELECT n.CUR_ID AS TASK_RESPONSE_ID, 'task_response_version' AS SOURCE, n.NODE_ID AS VERSION_ID, n.IS_ROOT, n.IS_CURRENT, n.DEPTH AS CHAIN_DEPTH,
  NULL::NUMBER AS REVIEW_KIND, NULL::VARCHAR AS KIND_NAME, t.STATUS::NUMBER AS STATUS, t.STATUS_CHANGE_REASON AS STATUS_CHANGE_REASON, t.REVIEWED AS REVIEWED,
  t.REVIEWED_AT AS REVIEWED_AT, t.REVIEWED_BY_ID AS REVIEWED_BY_ID, t.REVIEW_SCORE::FLOAT AS REVIEW_SCORE, t.REVIEW_SCORE_FOR_CURRENT::FLOAT AS REVIEW_SCORE_FOR_CURRENT,
  LEFT(t.REVIEW_COMMENT, 1500) AS COMMENT_TEXT, NULL::FLOAT AS SCORE, COALESCE(t.REVIEWED_AT, t.UPDATED_AT) AS EVENT_AT
FROM nodes n JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASK_RESPONSES t ON t.ID = n.NODE_ID AND t.CREATED_AT >= DATEADD('day', -96, CURRENT_TIMESTAMP())
WHERE n.CUR_ID NOT IN (SELECT CUR_ID FROM cancelled)
  AND (COALESCE(t.REVIEWED, FALSE) OR t.REVIEW_SCORE IS NOT NULL OR t.REVIEW_COMMENT IS NOT NULL OR t.STATUS = 9
       OR (t.STATUS_CHANGE_REASON IS NOT NULL AND t.STATUS_CHANGE_REASON <> 'Submitted by worker'))
UNION ALL
SELECT n.CUR_ID, 'work_review', w.TASK_RESPONSE_ID, n.IS_ROOT, n.IS_CURRENT, n.DEPTH, w.REVIEW_KIND::NUMBER,
  CASE w.REVIEW_KIND WHEN 1 THEN 'ai_detection_score' WHEN 8 THEN 'ai_detection_score_text_only' WHEN 17 THEN 'ai_detection_score_pangram' WHEN 19 THEN 'ai_detection_z_score'
    WHEN 15 THEN 'autotyper_detected' WHEN 16 THEN 'ai_agent_detected' WHEN 7 THEN 'copy_paste_timing' WHEN 3 THEN 'similarity_score' ELSE 'human_or_llm_review' END,
  NULL::NUMBER, NULL::VARCHAR, NULL::BOOLEAN, NULL::TIMESTAMP_NTZ, NULL::VARCHAR, NULL::FLOAT, NULL::FLOAT, LEFT(TO_VARCHAR(w.RESULT), 1500), w.SCORE::FLOAT, w.CREATED_AT
FROM nodes n JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.WORK_REVIEWS w ON w.TASK_RESPONSE_ID = n.NODE_ID
WHERE n.CUR_ID NOT IN (SELECT CUR_ID FROM cancelled) AND w.CREATED_AT >= DATEADD('day', -96, CURRENT_TIMESTAMP())
  AND NOT COALESCE(w._FIVETRAN_DELETED, FALSE) AND w.REVIEW_KIND IN (1, 2, 3, 5, 7, 8, 9, 15, 16, 17, 19)
"""
    wi_table_rows['REVIEW_EVENTS'] = wi_refresh('REVIEW_EVENTS', WI_SQL_REVIEW)
    _rv = wi_dc.query("SELECT COUNT(*) AS ROWS_, COUNT_IF(SOURCE = 'task_response_version') AS VERSIONS, COUNT_IF(SOURCE = 'work_review') AS WORK_REVIEWS, COUNT_IF(STATUS = 9) AS REJECTED FROM %s.REVIEW_EVENTS WHERE EUID IN (%s)" % (WI_SCHEMA, WI_EU_LIST))
    print('REVIEW_EVENTS:', _rv.to_dict('records')[0])
    wi_mark('REVIEW_EVENTS')
    wi_done_review = RUN_ID
