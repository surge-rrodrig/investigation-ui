# Cell 50: Timeline heading
# type CODE, cellId 32be6a5b-c8f0-5569-b750-06de8910e3f3
# app tab: Overview

# Heading of the Timeline section, the last on the page (always shown: its date range, chart and Worker Time components are native Hex cells, which cannot sit inside a collapsed section).
from IPython.display import HTML, display
display(HTML('<div style="background:#1f2937;border:1px solid #374151;border-radius:8px;padding:10px 18px;font-family:sans-serif;color:#f9fafb"><span style="font-size:14px;font-weight:700">%s</span>'
             ' <span style="font-size:12px;color:#9ca3af;margin-left:8px">%s</span></div>' % (wi_t("timeline.title"), wi_t("timeline.note"))))
