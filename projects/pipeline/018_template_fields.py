# Cell 18: TEMPLATE_FIELDS
# type CODE, cellId 361e9d4b-fde4-4383-b43a-22c2e5b1485e

if WI_IDLE:
    print('idle run (no pending request): cell skipped')
else:
    _wi_dep_wi_done_templates = wi_done_time  # runs after the previous step (Hex may otherwise reorder independent cells)
    # TEMPLATE_FIELDS: what the template itself says about each field (parity item 16). Derived from the ITEMS columns first; the Jev purpose guess is only the fallback
    # (the context step records which source decided in FIELD_PURPOSE.PURPOSE_SOURCE). Ported from the skill's template_anchors.py:
    #  app-filled field = the application writes content into it (PREEXISTING_ANNOTATIONS, LLM_MODEL_ID, USE_FOR_RLHF_EDITING, a model/agent/chat item type, a validationButton in the
    #                     item text, a generation config): text arriving there is context, never an unexplained arrival;
    #  deliverable      = a free-response (ITEM_TYPES.DATA_FIELD 'fr') field that is not app-filled and not the copy/paste log: the worker's own writing;
    #  paste-disabled   = VALIDATION_CONDITIONS / ADVANCED_OPTIONS name a paste restriction (none seen in the data so far);
    #  copy button      = a copy_paste_button item type or a copyButton function in an item text (legitimate copying of generated output);
    #  copy/paste log   = ITEMS.IS_COPY_PASTE_LOG.
    # Rows: every item that appears in the worker's events (source or destination) or root texts, plus the project's copy-button items. Global table, replaced per project.
    WI_SQL_TEMPLATE_FIELDS = """
SELECT i.PROJECT_ID AS PROJECT_ID, i.ID AS ITEM_ID, i.LABEL AS LABEL, i.ITEM_TYPE_ID AS ITEM_TYPE_ID, t.NAME AS ITEM_TYPE_NAME, t.DATA_FIELD AS ITEM_DATA_FIELD,
  COALESCE(t.DATA_FIELD = 'fr', FALSE) AS IS_FREE_RESPONSE,
  ARRAY_TO_STRING(ARRAY_COMPACT(ARRAY_CONSTRUCT(
    IFF(COALESCE(i.PREEXISTING_ANNOTATIONS, '') <> '', 'prepopulated from task data (PREEXISTING_ANNOTATIONS)', NULL),
    IFF(i.LLM_MODEL_ID IS NOT NULL, 'LLM_MODEL_ID set', NULL),
    IFF(COALESCE(i.USE_FOR_RLHF_EDITING, FALSE), 'RLHF editing field', NULL),
    IFF(t.DATA_FIELD IN ('model', 'llm', 'api_call', 'multi_api_call', 'agent_trajectory', 'harbor', 'taiga_fetch_payload'), 'model-output item type ' || t.DATA_FIELD, NULL),
    IFF(t.DATA_FIELD = 'chat', 'chat transcript item type', NULL),
    IFF(REGEXP_LIKE(COALESCE(i.TEXT, ''), '.*validationButton[[:space:]]*[|].*', 's'), 'validationButton in item text', NULL),
    IFF(TO_VARCHAR(i.ADVANCED_OPTIONS) ILIKE '%multi_api_call%' OR TO_VARCHAR(i.MODEL_ADVANCED_OPTIONS) ILIKE '%multi_api_call%', 'generation config (multi_api_call)', NULL)
  )), '; ') AS APP_FILLED_REASONS,
  (TO_VARCHAR(i.VALIDATION_CONDITIONS) ILIKE '%paste%' OR TO_VARCHAR(i.ADVANCED_OPTIONS) ILIKE '%reject_if_paste%') AS PASTE_DISABLED,
  (COALESCE(t.DATA_FIELD = 'copy_paste_button', FALSE) OR REGEXP_LIKE(COALESCE(i.TEXT, ''), '.*copyButton[[:space:]]*[|].*', 's')) AS HAS_COPY_BUTTON,
  COALESCE(i.IS_COPY_PASTE_LOG, FALSE) AS IS_COPY_PASTE_LOG,
  (i.DELETED_AT IS NOT NULL) AS ITEM_DELETED
FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.ITEMS i
LEFT JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.ITEM_TYPES t ON t.ID = i.ITEM_TYPE_ID
WHERE NOT COALESCE(i._FIVETRAN_DELETED, FALSE)
  AND i.PROJECT_ID IN (SELECT DISTINCT PROJECT_ID FROM __S__.RESP_SCOPE WHERE EUID IN (__EUIDS__))
  AND (i.ID IN (SELECT DEST_ITEM_ID FROM __S__.EVENTS WHERE DEST_ITEM_ID IS NOT NULL UNION SELECT SRC_ITEM_ID FROM __S__.EVENTS WHERE SRC_ITEM_ID IS NOT NULL
               UNION SELECT ITEM_ID FROM __S__.ROOT_FIELD_TEXT)
       OR t.DATA_FIELD = 'copy_paste_button')
""".replace("__S__", WI_SCHEMA).replace("__EUIDS__", WI_EU_LIST)
    _tpl_sel = ("SELECT s.*, (s.APP_FILLED_REASONS <> '') AS APP_FILLED, "
                "(s.IS_FREE_RESPONSE AND s.APP_FILLED_REASONS = '' AND NOT s.IS_COPY_PASTE_LOG) AS IS_DELIVERABLE, "
                "IFF(s.APP_FILLED_REASONS <> '', 'ai_output', NULL) AS TEMPLATE_PURPOSE, CURRENT_TIMESTAMP() AS DERIVED_AT FROM (%s) s" % WI_SQL_TEMPLATE_FIELDS)
    _tpl_cols_now = wi_table_columns('TEMPLATE_FIELDS')
    _tpl_new_cols = [str(c).upper() for c in wi_dc.query("SELECT * FROM (%s) WHERE FALSE" % _tpl_sel).columns]
    if _tpl_cols_now and [c.upper() for c in _tpl_cols_now] != _tpl_new_cols:
        wi_dc.query("DROP TABLE %s.TEMPLATE_FIELDS" % WI_SCHEMA)
        _tpl_cols_now = []
    if not _tpl_cols_now:
        wi_dc.query("CREATE TABLE %s.TEMPLATE_FIELDS AS SELECT * FROM (%s) WHERE FALSE" % (WI_SCHEMA, _tpl_sel))
    wi_dc.query("DELETE FROM %s.TEMPLATE_FIELDS WHERE PROJECT_ID IN (SELECT DISTINCT PROJECT_ID FROM %s.RESP_SCOPE WHERE EUID IN (%s))" % (WI_SCHEMA, WI_SCHEMA, WI_EU_LIST))
    wi_dc.query("INSERT INTO %s.TEMPLATE_FIELDS SELECT * FROM (%s)" % (WI_SCHEMA, _tpl_sel))
    _tf = wi_dc.query("SELECT COUNT(*) AS FIELDS, COUNT(DISTINCT PROJECT_ID) AS PROJECTS, COUNT_IF(APP_FILLED) AS APP_FILLED, COUNT_IF(IS_DELIVERABLE) AS DELIVERABLE, COUNT_IF(PASTE_DISABLED) AS PASTE_DISABLED, "
                      "COUNT_IF(HAS_COPY_BUTTON) AS COPY_BUTTON, COUNT_IF(IS_COPY_PASTE_LOG) AS COPY_PASTE_LOG, COUNT_IF(ITEM_TYPE_NAME IS NULL) AS UNKNOWN_TYPE FROM %s.TEMPLATE_FIELDS "
                      "WHERE PROJECT_ID IN (SELECT DISTINCT PROJECT_ID FROM %s.RESP_SCOPE WHERE EUID IN (%s))" % (WI_SCHEMA, WI_SCHEMA, WI_EU_LIST))
    print('TEMPLATE_FIELDS:', _tf.to_dict('records')[0])
    wi_mark('TEMPLATE_FIELDS')
    wi_done_templates = RUN_ID
