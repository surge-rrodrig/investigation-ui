# Cell 29: Session recordings (Datadog)
# type CODE, cellId 7a3e1c90-2b4d-4e6f-8a1b-0c9d8e7f6a04
# app tab: Overview

# Session recordings (Datadog). Reads wi_dd_worker (one row), wi_dd_replay (recordings the pipeline read, with the replay-test results) and wi_dd_tasks (page views per task).
# Shows anomalies only: the investigation skill's replay tests (typing rhythm by character class, correction shape, mouse movement during typing, browser-agent operation,
# long fields typed fast with no pause, text that arrives without typing or a recorded paste, text deleted and typed back). A test without enough typed text is not judged, and the card says how many recordings had enough. The panel opens by itself when there is an anomaly.
import json as _dc_json
import pandas as pd
from html import escape
from IPython.display import HTML, display

_dc_w = wi_dd_worker if wi_dd_worker is not None else pd.DataFrame()
_dc_r = wi_dd_replay if wi_dd_replay is not None else pd.DataFrame()
_dc_t = wi_dd_tasks if wi_dd_tasks is not None else pd.DataFrame()
_DC_BOX = "background:#1f2937;border:1px solid #374151;border-radius:8px;padding:14px 18px;font-family:sans-serif;color:#f9fafb;margin-bottom:12px"
_DC_SUB = "font-size:12px;color:#9ca3af"
_DC_REPLAY = 'https://app.datadoghq.com/rum/replay/sessions/%s?seed=%s'

def _dc_json_of(x, default):
    try:
        return _dc_json.loads(x) if isinstance(x, str) and x else default
    except Exception:
        return default

def _dc_dur(s):
    if s is None or pd.isna(s):
        return ''
    s = float(s)
    return wi_t('datadog.dur', h=int(s // 3600), m=int((s % 3600) // 60)) if s >= 3600 else wi_t('datadog.dur', h=None, m=int(round(s / 60)))

def _dc_flag(x, recording=False):
    """A flag's sentence: from the catalog when the pipeline named its key (wording step 3), else the pipeline's text as before."""
    t = wi_tk(x.get('key'), x.get('args')) if x.get('key') else None
    if t is not None:
        return escape(t)
    t = str(x.get('text'))
    return escape(t.replace(' in this recording', '') if recording else t) + '.'

def _dc_link(sid, vid, text=wi_t('verdict.rec.open', at_point=False), ts=None):
    """Link to a recording; with ts (epoch milliseconds) it opens at that moment."""
    if sid is None or vid is None or pd.isna(sid) or pd.isna(vid):
        return ''
    return '<a href="%s" target="_blank" style="color:#60a5fa;font-size:13px">%s &rarr;</a>' % (escape(_DC_REPLAY % (sid, vid) + (('&from=%d' % int(ts)) if ts else '')), text)

_dc_html = ''
if len(_dc_w):
    _dc_row = _dc_w.iloc[0]
    _dc_flags = _dc_json_of(_dc_row.get('flags'), [])
    _dc_read = [r for _, r in _dc_r.iterrows() if r.get('status') == 'ok'] if len(_dc_r) else []
    _dc_enough = _dc_rl = _dc_cp = _dc_masked = _dc_partly = 0
    _dc_items = []
    for r in _dc_read:
        res, fl = _dc_json_of(r.get('result'), {}), _dc_json_of(r.get('flags'), [])
        if (res.get('charclass') or {}).get('read') not in (None, 'INSUFFICIENT') or (res.get('typoshape') or {}).get('n_appends', 0) >= 500:
            _dc_enough += 1
        _dc_mk = res.get('mask') or {}      # the recorder masks every input field of this recording: typing cannot be read (not the same as nothing typed)
        _dc_masked += 1 if (_dc_mk.get('fields') and _dc_mk.get('masked_fields') == _dc_mk.get('fields')) else 0
        _dc_partly += 1 if (_dc_mk.get('masked_fields') and _dc_mk.get('masked_fields') < (_dc_mk.get('fields') or 0)) else 0      # some fields masked: typing is read in the others only
        _dc_rl += 1 if (res.get('readlat') or {}).get('gated_inputs') else 0
        _dc_cp += int((res.get('roundtrip') or {}).get('copies') or 0)
        _dc_ts = min([x['ts'] for x in fl if x.get('ts')] or [0]) or None
        if fl:
            _dc_items.append('<div style="border-left:3px solid #f87171;padding:6px 0 6px 12px;margin:10px 0"><div style="%s;line-height:1.7">%s &middot; %s &middot; %s</div>%s<div style="margin-top:4px">%s</div></div>' % (
                _DC_SUB, escape(str(r.get('project_name') or wi_t('datadog.item.task', id=r.get('task_id')))), wi_t('verdict.when', t=wi_pt(r['started_at']).strftime('%Y-%m-%d %H:%M') if not pd.isna(r.get('started_at')) else ''), wi_t('datadog.item.on_page', dur=_dc_dur(r.get('time_spent_s'))),
                ''.join('<div style="font-size:14px;margin:3px 0">%s</div>' % _dc_flag(x, True) for x in fl), _dc_link(r.get('session_id'), r.get('view_id'), wi_t('verdict.rec.open', at_point=bool(_dc_ts)), _dc_ts)))
    _dc_n_read, _dc_n_cand = len(_dc_read), int(_dc_row['replay_candidates']) if not pd.isna(_dc_row.get('replay_candidates')) else 0
    if _dc_flags:
        _dc_head = '<span style="color:#f87171">%s</span> &mdash; %s' % (wi_t('datadog.head.title'), wi_t('datadog.head.flags', n=len(_dc_flags), m=_dc_n_read))
    else:
        _dc_head = '%s <span style="font-weight:400;%s">&mdash; %s</span>' % (wi_t('datadog.head.title'), _DC_SUB, wi_t('datadog.head.read', n=_dc_n_read))
    _dc_body = ''.join('<div style="font-size:14px;margin:8px 0;border-left:3px solid #f87171;padding-left:12px">%s</div>' % _dc_flag(x) for x in _dc_flags)
    if _dc_flags:
        _dc_extra = ''.join(' ' + t for c, t in (('fast_after_output', wi_t('datadog.check_first.fast_after_output')), ('typed_roundtrip', wi_t('datadog.check_first.typed_roundtrip')))
                            if any(x.get('code') == c for x in _dc_flags))      # one extra sentence per flag type that has its own look-alike
        _dc_body += ('<div style="%s;margin-top:2px">%s</div>' % (_DC_SUB, wi_t('datadog.check_first', extra=_dc_extra)))
    _dc_body += ''.join(_dc_items)
    _dc_cov = [wi_t('datadog.cov.read', n=_dc_n_read, m=_dc_n_cand)]      # sentences, joined with a space
    if _dc_n_read:
        _dc_cov += ([wi_t('datadog.cov.masked', k=_dc_masked)] if _dc_masked else []) + ([wi_t('datadog.cov.partly_masked', k=_dc_partly)] if _dc_partly else []) \
            + ([] if _dc_masked >= _dc_n_read else [wi_t('datadog.cov.typing.rest') if (_dc_masked and not _dc_enough) else wi_t('datadog.cov.typing', n=_dc_enough)]) \
            + [wi_t('datadog.cov.readlat', n=_dc_rl, c=_dc_cp)]
    _dc_cov.append(wi_t('datadog.cov.fetched', t=wi_pt(_dc_row['fetched_at']).strftime('%Y-%m-%d %H:%M')))
    if 'long_pastes' in _dc_row.index and not pd.isna(_dc_row['long_pastes']) and int(_dc_row['long_pastes']) > 0:
        _dc_cov.append(wi_t('datadog.cov.long_pastes', n=int(_dc_row['long_pastes']), longest=int(_dc_row['longest_paste'])))
    _dc_nl = _dc_json_of(_dc_row.get('notes'), None)      # the note's items as {key, args} (wording step 3); each from the catalog, joined as the pipeline joins them
    _dc_nt = [wi_tk(x.get('key'), x.get('args')) for x in _dc_nl] if isinstance(_dc_nl, list) and _dc_nl and all(isinstance(x, dict) for x in _dc_nl) else None
    _dc_note = '; '.join(_dc_nt) if _dc_nt and None not in _dc_nt else _dc_row.get('note')
    if isinstance(_dc_note, str) and _dc_note:
        _dc_cov.append(escape(_dc_note[:1].upper() + _dc_note[1:]) + '.')
    _dc_body += '<div style="%s;margin-top:8px">%s</div>' % (_DC_SUB, ' '.join(_dc_cov))
    _dc_tt = _dc_t[_dc_t['in_window'].fillna(False).astype(bool)] if len(_dc_t) else _dc_t
    if len(_dc_tt):
        _dc_td = 'padding:3px 14px 3px 0;font-size:13px;white-space:nowrap'
        _dc_rows = ''.join('<tr><td style="%s;white-space:normal">%s</td><td style="%s">%s</td><td style="%s">%d</td><td style="%s">%s</td><td style="%s">%s</td><td style="%s">%s</td><td style="%s">%s</td></tr>' % (
            _dc_td, escape(str(r.get('project_name') or '')), _dc_td, wi_pt(r['first_at']).strftime('%Y-%m-%d %H:%M') if not pd.isna(r.get('first_at')) else '', _dc_td, int(r['views']),
            _dc_td, _dc_dur(r.get('time_s')), _dc_td, _dc_dur(r.get('fg_s')), _dc_td, (wi_t('datadog.table.pastes', n=int(r['pastes']), chars=int(r.get('paste_chars') or 0))) if r.get('pastes') else '',
            _dc_td, _dc_link(r.get('session_id'), r.get('view_id'), wi_t('datadog.table.open')) if bool(r.get('has_replay')) else '') for _, r in _dc_tt.head(60).iterrows())
        _dc_th = 'text-align:left;padding:3px 14px 3px 0;font-size:12px;color:#9ca3af;font-weight:400'
        _dc_body += ('<details style="margin-top:8px"><summary style="cursor:pointer;%s">%s</summary>'
                     '<table style="border-collapse:collapse;margin-top:6px"><tr>%s</tr>%s</table>%s</details>') % (
            _DC_SUB, wi_t('datadog.time.summary', open=_dc_dur(_dc_tt['time_s'].sum()), fg=_dc_dur(_dc_tt['fg_s'].sum()), n=len(_dc_tt)),
            ''.join('<th style="%s">%s</th>' % (_dc_th, h) for h in (wi_t('projscore.col.project'), wi_t('datadog.table.first_opened'), wi_t('datadog.table.page_views'), wi_t('datadog.table.on_page'), wi_t('datadog.table.foreground'), wi_t('datadog.table.pastes_head'), wi_t('datadog.table.recording'))), _dc_rows,
            ('<div style="%s;margin-top:4px">%s</div>' % (_DC_SUB, wi_t('datadog.table.top60'))) if len(_dc_tt) > 60 else '')
    _dc_html = '<details%s style="%s%s"><summary style="cursor:pointer;font-size:%s;font-weight:700">%s</summary>%s</details>' % (
        ' open' if _dc_flags else '', _DC_BOX, ';border-color:#f87171' if _dc_flags else '', '18px' if _dc_flags else '14px', _dc_head, _dc_body)
display(HTML(_dc_html))
