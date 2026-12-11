# Cell 39: Cards: prior verdicts
# type CODE, cellId db695028-c8ec-5f03-97fc-47e7f64a84cb

# Cards, part 2: prior verdicts. Copied from the one-worker app's cells "Admin actions list" (its helpers; the list itself is not shown here) and "Prior verdicts".
# Change them in the one-worker app; do not edit here.
import re
import re as _pv_re
import pandas as pd
from html import escape

_AA_VERB = {'soft_ban': 'adminlist.verb.soft_ban', 'site_block': 'adminlist.verb.site_block', 'site_block_removed': 'adminlist.verb.site_block_removed',
            'system_warning': 'adminlist.verb.system_warning', 'site_approval': 'adminlist.verb.site_approval'}
_AA_VERB_PROJECT = {'project_block': 'adminlist.verb.project_block', 'project_block_removed': 'adminlist.verb.project_block_removed'}      # project: one named; n: several counted; neither: none known
_AA_REASON_RULES_ENGINE = 4      # reason_code of "Rules engine"
_AA_RED, _AA_AMBER, _AA_GRAY = '#f87171', '#fbbf24', '#6b7280'
_AA_ROUTINE = re.compile(r'^\s*(Background check|Identity verification) was approved\b', re.I)
_AA_AGENCY = re.compile(r'^\s*(Agency:|Legacy agency applicant|worker from competitive recruiting pilot|Ended \d+ week recruit commitment)', re.I)

def _aa_low(cat, code, polarity, detail):
    """True for an entry that is not a red flag: it goes to the collapsed lower-priority section."""
    if cat == 'Enforcement':
        return code == 'site_approval'
    if cat == 'Flag':
        return polarity.lower().startswith('positive')
    return bool((_AA_ROUTINE.match(detail) and 'reason:' not in detail.lower()) or _AA_AGENCY.match(detail))
_AA_URL = re.compile(r'https?://[^\s<>"]+')

def _aa_s(x):
    return '' if x is None or (isinstance(x, float) and pd.isna(x)) or x is pd.NaT else str(x).strip()

def _aa_code(x):
    return None if x is None or pd.isna(x) else int(x)

def _aa_yes(x):
    return False if x is None or pd.isna(x) else bool(x)

def _aa_when(ts):
    t = wi_pt(ts)
    return '%s %d, %d, %d:%02d %s' % (t.strftime('%b'), t.day, t.year, (t.hour % 12) or 12, t.minute, 'AM' if t.hour < 12 else 'PM')

def _aa_sentence(event, text):
    """The whole line: the event, then the note text in quotes (or a period); links shown as short links instead of raw addresses."""
    text = _aa_s(text)
    urls = _AA_URL.findall(text)
    rest = re.sub(r'\s+', ' ', _AA_URL.sub('', text)).strip()
    if len(rest) > 400:
        rest = rest[:400].rstrip() + '…'
    links = ''.join(' <a href="%s" target="_blank" style="color:#60a5fa">%s</a>' % (escape(u), wi_t('adminlist.link.slack') if 'slack.com' in u else wi_t('adminlist.link.other')) for u in urls)
    return wi_t('adminlist.line', event=event, note=escape(rest)) + links

def _aa_events(df):
    rows = [{k: r[k] for k in df.columns} for _, r in df.sort_values('event_at', ascending=False).iterrows()]
    flags = [r for r in rows if _aa_s(r['category']) == 'Flag']
    main, low = [], []
    for r in rows:
        cat, code, rcode = _aa_s(r['category']), _aa_s(r['action_code']), _aa_code(r['reason_code'])
        if cat == 'Enforcement' and code not in _AA_VERB and code not in _AA_VERB_PROJECT:      # an action this list has no sentence for
            continue
        out = low if _aa_low(cat, code, _aa_s(r['flag_polarity']), _aa_s(r['detail'])) else main
        if cat == 'Note' and any(_aa_s(f['detail']) == _aa_s(r['detail']) and _aa_s(f['actor_euid']) == _aa_s(r['actor_euid'])
                                 and abs((pd.to_datetime(f['event_at']) - pd.to_datetime(r['event_at'])).total_seconds()) <= 5 for f in flags):
            continue                                             # the note that came with a flag: shown once, on the flag
        prev = out[-1] if out else None
        if (cat == 'Enforcement' and _aa_s(r['project_name']) and prev and prev['cat'] == cat and prev['code'] == code and prev['rcode'] == rcode
                and prev['actor'] == _aa_s(r.get('actor_name')) and _aa_s(r['detail']) == prev['detail'] and prev['projects']
                and abs((pd.to_datetime(prev['last']) - pd.to_datetime(r['event_at'])).total_seconds()) <= 300):
            prev['projects'].append(_aa_s(r['project_name']))    # same action, actor and note text, each within five minutes of the one before: one entry
            prev['last'] = r['event_at']
            continue
        out.append({'cat': cat, 'code': code, 'rcode': rcode, 'admin_reason': _aa_yes(r['admin_reason']), 'reason': _aa_s(r['reason']), 'flag': _aa_s(r['flag_name']), 'actor': _aa_s(r.get('actor_name')), 'at': r['event_at'], 'last': r['event_at'], 'detail': _aa_s(r['detail']),
                    'projects': [_aa_s(r['project_name'])] if _aa_s(r['project_name']) else []})
    return main, low

def _aa_line(e, muted=False):
    actor = escape(e['actor']) if e['actor'] else ''
    bullets = ''
    if e['cat'] == 'Enforcement':
        many = len(e['projects']) > 1
        if e['code'] in _AA_VERB_PROJECT:
            what = wi_t(_AA_VERB_PROJECT[e['code']], n=len(e['projects']) if many else None, project=escape(e['projects'][0]) if e['projects'] and not many else None)
        else:
            what = wi_t(_AA_VERB[e['code']])
            if e['projects']:
                what = '%s (<b>%s</b>)' % (what, escape(e['projects'][0]))
        if e['admin_reason']:      # a reason an admin picked
            event = wi_t('adminlist.event.for_reason', what=what, reason=escape(e['reason']), actor=actor)
        elif e['rcode'] == _AA_REASON_RULES_ENGINE:
            event = wi_t('adminlist.event.by', what=what, actor=actor)      # no actor: "by the rules engine"
        elif e['reason']:          # a threshold or platform reason, as a lower-case clause after the sentence
            reason = escape(e['reason'][0].lower() + e['reason'][1:])
            event = wi_t('adminlist.event.reason', what=what, actor=actor, reason=reason)
        else:
            event = wi_t('adminlist.event.by', what=what, actor=actor) if actor else what
        if many:      # one project per line (Ruben, 2026-12-03: a run-on list of names is illegible); a name that occurs more than once is shown once with its count
            _names = sorted(dict.fromkeys(e['projects']), key=lambda p: (re.sub(r'^[^0-9A-Za-z]+', '', p).casefold(), p))     # alphabetical, ignoring a leading emoji or bracket
            bullets = '<ul style="margin:6px 0 0 0;padding-left:20px;font-size:13px;line-height:1.6">%s</ul>' % ''.join(
                '<li>%s%s</li>' % (escape(p), (' <span style="color:#9ca3af">&times;%d</span>' % e['projects'].count(p)) if e['projects'].count(p) > 1 else '') for p in _names)
        color = _AA_RED if e['code'] in ('soft_ban', 'site_block') else _AA_GRAY if e['code'] in ('project_block_removed', 'site_block_removed', 'site_approval') else _AA_AMBER
    else:
        what = wi_t('adminlist.flagged', flag=escape(e['flag'])) if e['cat'] == 'Flag' else wi_t('adminlist.note.pinned') if e['code'] == 'note_pinned' else wi_t('adminlist.note.plain')
        event = wi_t('adminlist.event.by', what=what, actor=actor) if actor else what
        color = _AA_AMBER if e['cat'] == 'Flag' else _AA_GRAY
    return ('<div style="border-left:3px solid %s;padding:4px 0 4px 12px;margin:10px 0"><div style="font-size:12px;color:#9ca3af">%s</div>'
            '<div style="font-size:%s;margin-top:2px;line-height:1.5">%s%s</div></div>' % (_AA_GRAY if muted else color, _aa_when(e['at']), '13px;color:#d1d5db' if muted else '14px;color:#f9fafb',
                                                                                              _aa_sentence(event, e['detail']), bullets))

def wi_section(title, meta, body):
    """A collapsed section: the title and a short count stay visible, the body opens on click."""
    return ('<details style="background:#1f2937;border:1px solid #374151;border-radius:8px;padding:14px 18px;font-family:sans-serif;color:#f9fafb">'
            '<summary style="cursor:pointer;font-size:14px;font-weight:700">%s%s</summary><div style="margin-top:10px">%s</div></details>'
            % (title, (' <span style="font-weight:400;font-size:12px;color:#9ca3af">&mdash; %s</span>' % meta) if meta else '', body))

def sw_prior_verdicts(_aa_ev, suspicious_teams):
    """Prior verdicts of one worker: _aa_ev is the main list _aa_events() returns for the worker's admin actions."""
    _PV_NOTE = _pv_re.compile(r'llm|\bai\b|chat ?gpt|\bgpt\b|claude|gemini|cheat|paste|inflat|investigat|fraud|suspicious|suspect|warn|\bban|block|duplicate|multiple accounts|plagiar', _pv_re.I)
    _PV_KIND = {'confirmed': wi_t('prior.kind.confirmed'), 'detector_high': wi_t('prior.kind.detector_high'), 'detector_mid': wi_t('prior.kind.detector_mid'), 'suspected': wi_t('prior.kind.suspected'), 'cleared': wi_t('prior.kind.cleared')}

    def _pv_is(e):
        if e['cat'] == 'Enforcement':
            return (e['admin_reason'] or e['rcode'] == 0) and e['code'] in ('site_block', 'soft_ban', 'system_warning', 'project_block', 'site_block_removed')      # reason_code 0: "Admin action"
        if e['cat'] == 'Flag':
            return True
        return bool(_PV_NOTE.search(e['detail'] or ''))

    _pv_ev = [e for e in _aa_ev if _pv_is(e)]
    _pv_teams = suspicious_teams if suspicious_teams is not None else pd.DataFrame()
    _pv_html = ''
    if _pv_ev or len(_pv_teams):
        _pv_body = ''.join(_aa_line(e) for e in _pv_ev[:4])
        if len(_pv_ev) > 4:
            _pv_body += '<details style="margin-top:6px"><summary style="cursor:pointer;font-size:12px;color:#9ca3af">%s</summary>%s</details>' % (wi_t('prior.show_more', n=len(_pv_ev) - 4), ''.join(_aa_line(e) for e in _pv_ev[4:]))
        if len(_pv_teams):
            _pv_body += '<div style="border-left:3px solid #6b7280;padding:4px 0 4px 12px;margin:10px 0;font-size:14px;line-height:1.6">%s</div>' % wi_t('prior.teams', teams='; '.join(
                '%s <span style="color:#9ca3af">%s</span>' % (escape(str(r['team_name'])), wi_t('prior.team_meta', kind=_PV_KIND.get(r['kind'], str(r['kind'])),
                                                                                                                         added=None if pd.isna(r['added_at']) else wi_pt(r['added_at']).strftime('%b %-d, %Y')))
                for _, r in _pv_teams.iterrows()))
        _pv_n = len(_pv_ev) + len(_pv_teams)      # every entry and every team counts
        _pv_html = ('<details open style="background:#1f2937;border:1px solid #374151;border-radius:8px;padding:14px 18px;font-family:sans-serif;color:#f9fafb;margin-bottom:12px">'
                    '<summary style="cursor:pointer;font-size:14px;font-weight:700">%s <span style="font-weight:400;font-size:12px;color:#9ca3af">&mdash; %s</span></summary>%s</details>'
                    % (wi_t('prior.title'), wi_t('prior.n_on_record', n=_pv_n), _pv_body))
    return _pv_html
