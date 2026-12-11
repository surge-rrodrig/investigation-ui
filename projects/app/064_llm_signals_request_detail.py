# Cell 64: LLM signals: request detail
# type CODE, cellId e156b87e-7ff0-484c-aae2-8012c741129d
# app tab: Overview

# The full request / coverage sentence, in muted type under the request row. Empty for a worker that has never been analyzed or requested (the card says it all).
display(HTML(('<div style="font-family:sans-serif;font-size:12px;color:#6b7280;line-height:1.6">%s</div>' % escape(wi_request_detail)) if wi_request_detail else ''))
