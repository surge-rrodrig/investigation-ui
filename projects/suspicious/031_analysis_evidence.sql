-- Cell 31: Analysis: evidence
-- type SQL, cellId caa793af-1c8b-5533-8819-1535a5b62c80
-- output sw_evidence

-- Evidence rows of every worker on the page, read by the analysis cards (the one-worker app's "LLM signals: verdict evidence", for a list of workers).
-- Tier 1 = smoking gun, 2 = strong sign, 3 = needs a look.
select upper(euid) as "euid", tier as "tier", tier_label as "tier_label", category as "category", kind as "kind", project_id as "project_id", project_name as "project_name", task_id as "task_id",
       task_response_id as "task_response_id", field_label as "field_label", event_at as "event_at", quote as "quote", why as "why", text_length as "text_length", review_link as "review_link", field_length as "field_length", rule_text_changed as "rule_text_changed", item_id as "item_id", weight as "weight", detail as "detail",
       o_:LABEL_KEY::varchar as "label_key", o_:TEXT_KEY::varchar as "text_key", o_:QUOTE_KEY::varchar as "quote_key", to_json(o_:TEXT_ARGS) as "text_args"
from (select *, object_construct(*) as o_ from HEX_DATA.__WORKER_INVESTIGATION.evidence_t
      where upper(euid) in ({{ sw_euids | array }})
        and {{ sw_version }} <> '')      -- the pipeline's stamp: read again only after a pipeline run has written (see "Data version")
order by 1, category, tier, event_at
