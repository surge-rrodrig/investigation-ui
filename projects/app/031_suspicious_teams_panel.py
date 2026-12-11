# Cell 31: Suspicious teams panel
# type CODE, cellId 01a22cad-8bab-721c-8d81-ae7ffc95389e
# app tab: Overview

# Teams section (collapsed by default): memberships grouped by kind (the query above assigns the kind).
_TM_KINDS = [('confirmed', lambda n: wi_t('teams.kind.confirmed', n=n), '#f87171'), ('detector_high', lambda n: wi_t('teams.kind.detector_high', n=n), '#f87171'),
             ('detector_mid', lambda n: wi_t('teams.kind.detector_mid', n=n), '#facc15'), ('suspected', lambda n: wi_t('teams.kind.suspected', n=n), '#facc15'),
             ('cleared', lambda n: wi_t('teams.kind.cleared', n=n), '#86efac')]      # kind code, group heading with its count, color

def _tm_when(ts):
    return '' if pd.isna(ts) else ' <span style="color:#9ca3af;font-size:12px">%s</span>' % wi_t('teams.added', d=wi_pt(ts).strftime('%Y-%m-%d'))

n_teams = len(suspicious_teams)
if n_teams == 0:
    _tm_html = '<div style="font-size:13px;color:#9ca3af">%s</div>' % wi_t("teams.empty")
else:
    _tm_parts = []
    for _tm_k, _tm_head, _tm_color in _TM_KINDS:
        _tm_rows = suspicious_teams[suspicious_teams['kind'] == _tm_k]
        if not len(_tm_rows):
            continue
        _tm_items = "".join('<li style="padding:3px 0">%s%s</li>' % (escape(str(r['team_name'])), _tm_when(r['added_at'])) for _, r in _tm_rows.iterrows())
        _tm_parts.append('<div style="margin-bottom:12px"><div style="font-size:15px;font-weight:700;margin-bottom:4px;color:%s">%s</div>'
                         '<ul style="margin:0;padding-left:20px;font-size:14px">%s</ul></div>' % (_tm_color, _tm_head(len(_tm_rows)), _tm_items))
    _tm_html = "".join(_tm_parts)
display(HTML(wi_section(wi_t('teams.title'), wi_t('teams.count', n=n_teams), _tm_html)))
