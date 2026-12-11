# Cell 43: EVIDENCE_T: table copy of the evidence view (last step)
# type CODE, cellId 847d0022-88d2-4bf9-a451-782f8f238287

# Last step of every run (idle runs too: the Datadog and exposure steps above may have written). Replaces EVIDENCE_T and its stamp; see "Request queue: finish".
_et_dep = (wi_done_queue, wi_done_datadog, wi_done_gated, wi_done_exposure)      # runs after all four
wi_evidence_table_ok = wi_evidence_table_refresh('end of run')
wi_done_evidence_t = RUN_ID
