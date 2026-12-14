# Cell 5: Typed worker IDs and dropdown options
# type CODE, cellId 4d3b968b-7522-59d9-a270-996b536a4fdf

# Typed worker IDs, and the options of the dropdowns.
# The text box takes EUIDs or user IDs separated by spaces, commas or new lines. With IDs in the box the list below shows those workers, in the order typed;
# with the box empty it shows the hot list (the table HOT_LIST the private pipeline saves once per UTC day). At most SW_MAX_IDS IDs are used.
import re
import pandas as pd

SW_MAX_IDS = WIS_BULK_MAX_IDS
SW_APP_URL = 'https://app.hex.tech/15798ba7-5c1f-47af-861c-d2c680eb19a1/app/Worker-Investigation-0356aJJtzOD6DD5CxWTQ48/latest?_worker_override=%%22%s%%22'      # the one-worker app, opened on a worker

sw_tokens, sw_bad_tokens = [], []
for _sw_t in re.split(r'[\s,;]+', str(sw_ids_text or '')):
    _sw_k = _sw_t.strip('"\'()[]').lower()
    if not _sw_k:
        continue
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{5,39}', _sw_k):
        sw_bad_tokens.append(_sw_t)
    elif _sw_k not in sw_tokens:
        sw_tokens.append(_sw_k)
sw_tokens_cut = max(0, len(sw_tokens) - SW_MAX_IDS)
sw_tokens = sw_tokens[:SW_MAX_IDS]
sw_has_ids = bool(sw_tokens)
sw_tok_upper = [t.upper() for t in sw_tokens] or ['']      # EUIDs are upper case; a list for SQL is never empty
sw_tok_lower = list(sw_tokens) or ['']                     # user IDs are lower case

# Display time zone, as in the one-worker app: every time shown is Pacific time, labeled PT. The warehouse holds UTC.
WI_TZ = 'America/Los_Angeles'

def wi_pt(x):
    """A UTC time from the warehouse (naive means UTC) as a naive Pacific-time Timestamp; None and NaT pass through."""
    t = pd.to_datetime(x)
    if t is None or t is pd.NaT:
        return t
    return (t.tz_localize('UTC') if t.tzinfo is None else t).tz_convert(WI_TZ).tz_localize(None)

# "Review window": the same three windows as the one-worker app, without task counts (they would need a count per listed worker).
SW_WINDOW_DAYS = {wi_t('window.last_days', n=_d): _d for _d in WIS_WINDOW_OPTIONS_DAYS}
sw_window_options = pd.DataFrame([{'value': k, 'label': k} for k in SW_WINDOW_DAYS], columns=['value', 'label'])
# "Workers per page": every listed worker is drawn in full, so the page size decides how long a load takes.
SW_PAGE_SIZES = {wi_t('bulk.page.size', n=_n): _n for _n in WIS_BULK_PAGE_SIZES}
sw_page_size_options = pd.DataFrame([{'value': k, 'label': k} for k in SW_PAGE_SIZES], columns=['value', 'label'])
