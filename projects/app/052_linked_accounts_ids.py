# Cell 52: Linked accounts: ids
# type CODE, cellId 7520fdea-8abf-4dc8-9cc6-054b476e3767

# The ids of the linked accounts ("Linked accounts"), as a quoted list for the standing query. Only ids made of letters, digits, "-" and "_" are passed on
# (they are written into the query text); with none, the list holds one empty text and the standing query returns nothing.
import re as _li_re
try:
    _li = [str(x) for x in linked_candidates['user_id'].tolist()] if linked_candidates is not None and len(linked_candidates) else []
except Exception:
    _li = []
_li = sorted(set(x for x in _li if _li_re.fullmatch(r'[A-Za-z0-9_-]{1,64}', x)))
linked_n = len(_li)
linked_ids_sql = ', '.join("'%s'" % x for x in _li) if _li else "''"
