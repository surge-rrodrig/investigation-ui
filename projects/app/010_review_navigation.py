# Cell 10: Review navigation
# type CODE, cellId 9e5d178c-cd1b-4666-8715-d69ca26bb27d
# app tab: Overview

# Review navigation (prototype, Ruben 2026-12-03): the line between the "Previous" and "Next worker" buttons. Shows where the reviewer is in the worker list.
# The buttons are native Hex inputs; the stepping itself happens in the cell "Effective worker". (Links were tried first: Hex opens them in a new tab, and HTML cells cannot navigate the page.)
from html import escape
from IPython.display import HTML, display

if (worker_override or '').strip():
    _nav_txt = wi_t('navpanel.override')
elif nav_index is None:
    _nav_txt = wi_t('navpanel.not_in_list')
else:
    _nav_txt = '<b>%s</b> &middot; %s%s' % (wi_t('navpanel.position', i=nav_index + 1, n=nav_total), escape(str(worker_id)),
        '')
display(HTML('<div style="font-family:sans-serif;font-size:14px;color:#6b7280;text-align:center;padding:6px 0">%s</div>' % _nav_txt))
