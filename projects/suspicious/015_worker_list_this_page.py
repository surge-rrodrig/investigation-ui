# Cell 15: Worker list: this page
# type CODE, cellId 7b874121-ebc3-5002-8fdf-388f33314783

# The workers on the page shown, and the stepping of the "Previous page" / "Next page" buttons (one pair above the list, one below; both do the same).
# A new list (other IDs pasted, or the box emptied) starts at its first page. A new page size keeps the page that holds the first worker shown.
# A Hex button is True only in the run its press starts, so a page load, "Refresh" or "Request analysis" never moves the page.
_sw_list_key = tuple(sw_all_euids)
if sw_nav['list'] != _sw_list_key:
    sw_nav['list'], sw_nav['first'] = _sw_list_key, 0
sw_nav['first'] = (min(sw_nav['first'], max(len(sw_all) - 1, 0)) // sw_per_page) * sw_per_page
if (sw_next_top or sw_next_bottom) and sw_nav['first'] + sw_per_page < len(sw_all):
    sw_nav['first'] += sw_per_page
elif (sw_prev_top or sw_prev_bottom) and sw_nav['first'] > 0:
    sw_nav['first'] -= sw_per_page
sw_page_rows = sw_all[sw_nav['first']:sw_nav['first'] + sw_per_page]
sw_euids = [str(r['euid']) for r in sw_page_rows] or ['']
sw_user_ids = [str(r['user_id']) for r in sw_page_rows] or ['']
sw_position_text = wi_t('bulk.page.option', a=sw_nav['first'] + 1, b=sw_nav['first'] + len(sw_page_rows), n=len(sw_all)) if sw_all else ''
