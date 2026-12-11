-- Cell 18: LLM signals: verdict evidence
-- type SQL, cellId 8d99a170-2f44-5194-a182-9c03fae9f169
-- output wi_verdict_evidence

-- evidence view version 2026-12-02f
-- LLM signals: evidence rows for the selected worker, read by the verdict card. Tier 1 = smoking gun, 2 = strong sign, 3 = needs a look.
-- label_key / text_key / quote_key / text_args (wording step 3): the catalog entries the pipeline names for tier_label / why / quote, and their values. Read through
-- object_construct(*) so the query still runs (NULLs) on an EVIDENCE_T written before the pipeline had these columns.
select tier as "tier", tier_label as "tier_label", category as "category", kind as "kind", project_id as "project_id", project_name as "project_name", task_id as "task_id",
       task_response_id as "task_response_id", field_label as "field_label", event_at as "event_at", quote as "quote", why as "why", text_length as "text_length", review_link as "review_link", field_length as "field_length", rule_text_changed as "rule_text_changed", item_id as "item_id", weight as "weight", detail as "detail",
       o_:LABEL_KEY::varchar as "label_key", o_:TEXT_KEY::varchar as "text_key", o_:QUOTE_KEY::varchar as "quote_key", to_json(o_:TEXT_ARGS) as "text_args"
from (select *, object_construct(*) as o_ from HEX_DATA.__WORKER_INVESTIGATION.evidence_t
      where upper(euid) = upper({{ worker_euid }})
        and {{ wi_version }} <> '')      -- the pipeline's stamp: read again only after a pipeline run has written (see "LLM signals: data version")
order by category, tier, event_at
