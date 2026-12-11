# Cell 54: Linked accounts: combine
# type CODE, cellId 9b546c69-f7f3-4b04-a20e-602e019264fa

# linked_accounts, with the columns and order it had as one SQL cell: the candidates ("Linked accounts") with their standing ("Linked accounts: standing"),
# red flag first, then by number of matching identifiers, then oldest account first; 50 at most.
import pandas as pd
_LA_COLS = ['euid', 'user_id', 'created_at', 'deleted', 'matched', 'signals', 'approval_status', 'blocked_at', 'soft_banned',
            'team_cheating', 'team_detector_high', 'team_suspected', 'red_flag']
_lc = linked_candidates if linked_candidates is not None else pd.DataFrame()
_ls = linked_standing if linked_standing is not None else pd.DataFrame()
if len(_lc):
    _lc = _lc.copy(); _lc['user_id'] = _lc['user_id'].astype(str)
    if len(_ls):
        _ls = _ls.copy(); _ls['user_id'] = _ls['user_id'].astype(str)
    else:
        _ls = pd.DataFrame(columns=['user_id', 'approval_status', 'blocked_at', 'soft_banned', 'team_cheating', 'team_detector_high', 'team_suspected'])
    _lm = _lc.merge(_ls, how='left', on='user_id')
    _lm['soft_banned'] = _lm['soft_banned'].map(lambda v: bool(v) if not pd.isna(v) else False)
    for _c in ('team_cheating', 'team_detector_high', 'team_suspected'):
        _lm[_c] = pd.to_numeric(_lm[_c], errors='coerce').fillna(0).astype(int)
    _lm['signals'] = pd.to_numeric(_lm['signals'], errors='coerce').fillna(0).astype(int)
    _lm['red_flag'] = _lm['blocked_at'].notna() | _lm['soft_banned'] | (_lm['team_cheating'] > 0) | (_lm['team_detector_high'] > 0)
    linked_accounts = _lm.sort_values(['red_flag', 'signals', 'created_at'], ascending=[False, False, True], kind='stable')[_LA_COLS].head(50).reset_index(drop=True)
else:
    linked_accounts = pd.DataFrame(columns=_LA_COLS)
