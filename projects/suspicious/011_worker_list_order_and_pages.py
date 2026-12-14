# Cell 11: Worker list: order and pages
# type CODE, cellId d6908853-9021-5a71-973c-b55051d8955e

# The list in its final order, and the page size. Typed IDs: the order typed; an ID no worker has is reported. Hot list: the query's order.

sw_all, sw_not_found = [], []
_sw_rows = sw_list_q.to_dict('records') if sw_list_q is not None and len(sw_list_q) else []
if sw_has_ids:
    _sw_by = {}
    for _sw_r in _sw_rows:
        _sw_by.setdefault(str(_sw_r['euid']).lower(), _sw_r)
        _sw_by.setdefault(str(_sw_r['user_id']).lower(), _sw_r)
    for _sw_tok in sw_tokens:
        if _sw_tok not in _sw_by:
            sw_not_found.append(_sw_tok)
        elif _sw_by[_sw_tok] not in sw_all:
            sw_all.append(_sw_by[_sw_tok])
else:
    sw_all = _sw_rows
sw_all_euids = [str(r['euid']) for r in sw_all] or ['']

sw_per_page = SW_PAGE_SIZES.get(sw_page_size, WIS_BULK_PAGE_SIZE_DEFAULT)
