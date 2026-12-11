# Cell 67: Linked accounts panel
# type CODE, cellId 11da53c8-b73d-48b4-b86d-97e95b77ee3f
# app tab: Overview

# Linked accounts section (collapsed by default). Reads linked_accounts (SQL cell "Linked accounts") and referrals (SQL cell "Referrals"). The red flag is a link to an account that was blocked,
# soft-banned or put on a cheating or detector-High team, not the link itself: those rows come first and in red.
import pandas as pd
from html import escape
from IPython.display import HTML, display

_la = linked_accounts if linked_accounts is not None else pd.DataFrame()
_rf = referrals if referrals is not None else pd.DataFrame()
_LA_BOX = 'padding:12px 0 2px 0;margin-top:12px;border-top:1px solid #374151'      # one part of the section

def _la_standing(r):
    out = []
    if not pd.isna(r['blocked_at']):
        out.append(wi_t('linkedpanel.blocked', date=wi_pt(r['blocked_at']).strftime('%Y-%m-%d')))
    if bool(r['soft_banned']):
        out.append(wi_t('linkedpanel.soft_banned'))
    if int(r['team_cheating']):
        out.append(wi_t('linkedpanel.cheating_teams', n=int(r['team_cheating'])))
    if int(r['team_detector_high']):
        out.append(wi_t('prior.kind.detector_high'))
    red = ', '.join(out)
    sus = wi_t('linkedpanel.suspected_teams', n=int(r['team_suspected'])) if int(r['team_suspected']) else ''
    return ' &middot; '.join(x for x in [('<span style="color:#f87171;font-weight:700">%s</span>' % escape(red)) if red else '',
                                         ('<span style="color:#facc15">%s</span>' % escape(sus)) if sus else ''] if x)

def _la_item(r, extra=''):
    return ('<li style="padding:4px 0;font-size:14px"><a href="https://app.surgehq.ai/surgers/%s" target="_blank" style="color:#60a5fa;text-decoration:none;font-family:ui-monospace,Menlo,monospace">%s</a>%s%s</li>'
            % (escape(str(r['euid'])), escape(str(r['euid'])), (' <span style="color:#9ca3af;font-size:12px">%s</span>' % extra) if extra else '',
               (' &middot; ' + _la_standing(r)) if _la_standing(r) else ''))

def _la_list(df, extra):
    """Red-flag rows up front; the rest behind "Show N more"."""
    red, rest = df[df['red_flag'].astype(bool)], df[~df['red_flag'].astype(bool)]
    more = ('<details style="margin-top:4px"><summary style="cursor:pointer;font-size:12px;color:#9ca3af">%s</summary><ul style="margin:4px 0 0 0;padding-left:20px">%s</ul></details>'
            % (wi_t('prior.show_more', n=len(rest)), ''.join(_la_item(r, extra(r)) for _, r in rest.iterrows()))) if len(rest) else ''
    return (('<ul style="margin:6px 0 0 0;padding-left:20px">%s</ul>' % ''.join(_la_item(r, extra(r)) for _, r in red.iterrows())) if len(red) else '') + more

_la_html = []
if len(_la):
    _la_red = int(_la['red_flag'].astype(bool).sum())
    _la_html.append('<div style="%s"><div style="font-size:16px;font-weight:700">%s%s</div>'
                    '<div style="font-size:12px;color:#9ca3af;margin-top:2px">%s</div>%s</div>'
                    % (_LA_BOX, wi_t('linkedpanel.title', n=len(_la)), (' <span style="color:#f87171;font-size:14px">&middot; %s</span>' % wi_t('linkedpanel.red_count', n=_la_red)) if _la_red else '', wi_t('linkedpanel.intro'),
                       _la_list(_la, lambda r: wi_t('linkedpanel.shares', matched=escape(str(r['matched']))))))
else:
    _la_html.append('<div style="%s;color:#9ca3af">%s</div>' % (_LA_BOX, wi_t('linkedpanel.none')))
if len(_rf):
    _rf_by, _rf_to = _rf[_rf['direction'] == 'referred_by'], _rf[_rf['direction'] == 'referred']
    _rf_parts = []
    if len(_rf_by):
        _rf_parts.append('<div style="font-size:14px;margin-top:8px">%s</div><ul style="margin:4px 0 0 0;padding-left:20px">%s</ul>' % (wi_t('linkedpanel.referred_by'), ''.join(_la_item(r) for _, r in _rf_by.iterrows())))
    if len(_rf_to):
        _rf_red = int(_rf_to['red_flag'].astype(bool).sum())
        _rf_parts.append('<div style="font-size:14px;margin-top:10px">%s%s</div>%s'
                         % (wi_t('linkedpanel.referred', n=len(_rf_to)), ('; <span style="color:#f87171;font-weight:700">%s</span>' % wi_t('linkedpanel.referred_red', n=_rf_red)) if _rf_red else '',
                            _la_list(_rf_to, lambda r: '')))
    _la_html.append('<div style="%s"><div style="font-size:16px;font-weight:700">%s</div>%s</div>' % (_LA_BOX, wi_t('linkedpanel.referrals'), ''.join(_rf_parts)))
# IP addresses (SQL cell "IP lookups"): the worker's signup and sign-in IPs that the platform's IP lookup marks as VPN, Tor or proxy. Unmarked IPs are not listed.
_ip = worker_ips if worker_ips is not None else pd.DataFrame()
if len(_ip):
    # what the lookup marks the IP as: code -> (label, color)
    _IP_KINDS = {'tor': (wi_t('linkedpanel.ip.tor'), '#f87171'), 'vpn_active': (wi_t('linkedpanel.ip.vpn_active'), '#facc15'),
                 'vpn': (wi_t('linkedpanel.ip.vpn'), '#facc15'), 'proxy': (wi_t('linkedpanel.ip.proxy'), '#9ca3af')}
    def _ip_kind(r):
        return 'tor' if bool(r['tor']) else 'vpn_active' if bool(r['active_vpn']) else 'vpn' if bool(r['vpn']) else 'proxy' if bool(r['proxy']) else ''
    _ip_rows = [(r, _ip_kind(r)) for _, r in _ip.iterrows() if _ip_kind(r)]
    _ip_sh = int(_ip['shared_accounts'].iloc[0]) if 'shared_accounts' in _ip.columns and not pd.isna(_ip['shared_accounts'].iloc[0]) else 0
    if _ip_rows or _ip_sh > 50:
        _ip_li = ''.join(
            '<li style="padding:4px 0;font-size:14px"><span style="color:%s;font-weight:700">%s</span> &middot; %s &middot; <span style="font-family:ui-monospace,Menlo,monospace">%s</span>'
            ' <span style="color:#9ca3af;font-size:12px">%s</span></li>' % (
                _IP_KINDS[k][1], _IP_KINDS[k][0], escape(str(r['used_for'])), escape(str(r['ip'])),
                escape(' · '.join(str(x) for x in (r.get('connection_type'), r.get('isp'), r.get('country'),
                       wi_t('linkedpanel.ip.fraud_score', n=int(r['fraud_score'])) if not pd.isna(r.get('fraud_score')) else None, wi_t('linkedpanel.ip.looked_up', date=wi_pt(r['looked_up_at']).strftime('%Y-%m-%d')) if not pd.isna(r.get('looked_up_at')) else None) if x is not None and not pd.isna(x) and str(x))))
            for r, k in _ip_rows)
        _la_html.append('<div style="%s"><div style="font-size:16px;font-weight:700">%s</div>'
                        '<div style="font-size:12px;color:#9ca3af;margin-top:2px">%s</div>'
                        '%s%s</div>' % (_LA_BOX, wi_t('linkedpanel.ip.title'), wi_t('linkedpanel.ip.intro'), ('<ul style="margin:6px 0 0 0;padding-left:20px">%s</ul>' % _ip_li) if _ip_rows else '',
                                       ('<div style="font-size:14px;margin-top:8px;color:#facc15">%s</div>' % wi_t('linkedpanel.ip.shared', n=_ip_sh)) if _ip_sh > 50 else ''))
display(HTML(wi_section(wi_t('linkedpanel.section'), wi_t('linkedpanel.section_count', n=len(_la), red=int(_la['red_flag'].astype(bool).sum()) if len(_la) else 0), ''.join(_la_html))))
