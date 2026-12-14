# Cell 59: Recent work list
# type CODE, cellId 8aa29ab1-8c88-4c05-9d98-ba25886cc082
# app tab: Overview

# Recent work section (Ruben, 2026-12-04; collapsed by default since 2026-12-09): the worker's submitted task responses of the last 30 days, newest first, grouped by day and, within a day, by project.
# Reads recent_work (SQL cell "Recent work") and recent_time (SQL cell "Recent work: time reports"). A day heading carries the date, so a row shows only the time;
# a project heading carries the linked project name once per day, and the time the worker reported on that project that day. A time report has no work date,
# so it sits on the day it was filed; a project with reports but no submission that day still gets its heading. Three days per page (a work-dense day is long),
# paged in the viewer's browser so turning a page does not rerun the app. Without scripts every day is shown.
import json
import pandas as pd
from html import escape
from IPython.display import HTML, display

_RW_DAYS_PER_PAGE = WIS_RECENT_WORK_DAYS_PER_PAGE
_RW_LIMIT = WIS_RECENT_WORK_MAX_ROWS      # the response query's row limit; said on the page when it is reached

def _rw_s(x):
    return '' if x is None or (isinstance(x, float) and pd.isna(x)) or x is pd.NaT else str(x).strip()

def _rw_time(ts):
    t = pd.to_datetime(ts)      # already Pacific time: converted once in _rw_days
    return wi_t('recent.time.am' if t.hour < 12 else 'recent.time.pm', h=(t.hour % 12) or 12, m=t.minute)

def _rw_day(d):
    t = pd.to_datetime(d)
    return '%s, %s %d, %d' % (t.strftime('%A'), t.strftime('%b'), t.day, t.year)

def _rw_reported(minutes):
    """'45 min reported', '2 h reported', '2 h 5 min reported'."""
    m = int(round(float(minutes)))
    return wi_t('recent.reported', h=m // 60, m=m % 60)      # h 0: minutes only; m 0 (and h): hours only

_RW_A = 'target="_blank" style="color:#60a5fa;text-decoration:none"'

def _rw_days(resp, rep):
    """{day: {project id: {'name', 'rows': [(submitted at, response id)], 'minutes'}}}, from the responses and the time reports."""
    days = {}
    for _, r in resp.iterrows():
        p = days.setdefault(wi_pt(r['submitted_at']).date(), {}).setdefault(_rw_s(r['project_id']), {'name': '', 'rows': [], 'minutes': 0.0})
        p['name'] = p['name'] or _rw_s(r['project_name'])
        p['rows'].append((wi_pt(r['submitted_at']), _rw_s(r['response_id'])))
    for _, r in rep.iterrows():
        p = days.setdefault(pd.to_datetime(r['day']).date(), {}).setdefault(_rw_s(r['project_id']), {'name': '', 'rows': [], 'minutes': 0.0})
        p['name'] = p['name'] or _rw_s(r['project_name'])
        p['minutes'] += float(r['minutes'] or 0)
    return days

def _rw_project(pid, p):
    rows = ''.join('<tr style="background:transparent"><td style="border:0;background:transparent;padding:3px 24px 3px 0;font-family:ui-monospace,Menlo,monospace;font-size:12px;white-space:nowrap">'
                   '<a href="https://app.surgehq.ai/projects/%s/review_task_response?task_response_id=%s" %s>%s</a></td>'
                   '<td style="border:0;background:transparent;padding:3px 0;white-space:nowrap;color:#d1d5db;font-size:13px">%s</td></tr>' % (escape(pid), escape(rid), _RW_A, escape(rid), _rw_time(at))
                   for at, rid in sorted(p['rows'], reverse=True))
    rep = ('<span style="color:#fbbf24;white-space:nowrap">%s</span>' % _rw_reported(p['minutes'])) if p['minutes'] > 0 else ''
    return ('<div style="margin:12px 0 0 0;padding-left:12px;border-left:2px solid #374151">'
            '<div style="font-size:14px;line-height:1.4"><a href="https://app.surgehq.ai/projects/%s" %s>%s</a>%s</div>%s</div>'
            % (escape(pid), _RW_A, escape(p['name'] or pid), (' <span style="color:#6b7280">&middot;</span> ' + rep) if rep else '',
               ('<table style="border-collapse:collapse;margin-top:4px">%s</table>' % rows) if rows else ''))

def _rw_day_block(day, projects):
    n = sum(len(p['rows']) for p in projects.values())
    mins = sum(p['minutes'] for p in projects.values())
    order = sorted(projects.items(), key=lambda kv: (max(kv[1]['rows'])[0].timestamp() if kv[1]['rows'] else float('-inf'), kv[1]['name']), reverse=True)   # latest submission first; report-only projects last
    meta = ' &middot; '.join(x for x in [wi_t('recent.responses', n=int(n)) if n else '', _rw_reported(mins) if mins > 0 else ''] if x)
    return ('<div class="rw-day" style="padding:14px 0;border-top:1px solid #374151"><div style="font-size:15px;font-weight:700">%s'
            '<span style="font-size:12px;font-weight:400;color:#9ca3af;margin-left:10px">%s</span></div>%s</div>'
            % (_rw_day(day), meta, ''.join(_rw_project(pid, p) for pid, p in order)))

def _rw_js_str(s):
    """A catalog text as a JavaScript string literal inside a <script> block; {first}, {last} and {total} are filled in the browser."""
    return json.dumps(s).replace('</', '<\\/')

_RW_JS = """(function(){var size=%d,days=document.querySelectorAll('.rw-day'),pages=Math.max(1,Math.ceil(days.length/size)),page=0;
var prev=document.getElementById('rw-prev'),next=document.getElementById('rw-next'),pos=document.getElementById('rw-pos');
function show(){for(var i=0;i<days.length;i++){days[i].style.display=(Math.floor(i/size)===page)?'':'none';}
var a=page*size+1,b=Math.min(days.length,(page+1)*size);pos.textContent=(a===b?%s:%s).split('{first}').join(a).split('{last}').join(b).split('{total}').join(days.length);
prev.disabled=page===0;next.disabled=page>=pages-1;prev.style.opacity=prev.disabled?0.4:1;next.style.opacity=next.disabled?0.4:1;}
prev.onclick=function(){if(page>0){page--;show();}};next.onclick=function(){if(page<pages-1){page++;show();}};
document.getElementById('rw-nav').style.display=pages>1?'flex':'none';show();})();""" % (_RW_DAYS_PER_PAGE, _rw_js_str(wi_t('recent.page.day')), _rw_js_str(wi_t('recent.page.days')))

_rw_df = recent_work if recent_work is not None else pd.DataFrame()
_rw_tm = recent_time if recent_time is not None else pd.DataFrame()
_rw_all = _rw_days(_rw_df, _rw_tm)
# rows the query left out because they are not the worker's own session (QC and delivery copies, callback projects); the count rides on every row of recent_work
_rw_hidden = int(_rw_df['hidden'].iloc[0]) if len(_rw_df) and 'hidden' in _rw_df.columns and not pd.isna(_rw_df['hidden'].iloc[0]) else 0
if not _rw_all:
    _rw_html = '<div style="font-size:13px;color:#9ca3af">%s</div>' % wi_t('recent.empty')
else:
    _rw_btn = 'background:#374151;color:#f9fafb;border:1px solid #4b5563;border-radius:6px;padding:4px 12px;font-size:13px;cursor:pointer'
    _rw_html = ('<div>%s</div>'
                '<div id="rw-nav" style="display:none;align-items:center;gap:12px;margin-top:4px;padding-top:12px;border-top:1px solid #374151"><button id="rw-prev" style="%s">%s</button>'
                '<span id="rw-pos" style="font-size:13px;color:#9ca3af"></span><button id="rw-next" style="%s">%s</button></div>'
                '<div style="font-size:12px;color:#9ca3af;margin-top:12px">%s</div><script>%s</script>'
                % (''.join(_rw_day_block(d, _rw_all[d]) for d in sorted(_rw_all, reverse=True)), _rw_btn, wi_t('recent.prev'), _rw_btn, wi_t('recent.next'),
                   ' '.join(x for x in [wi_t('recent.limit', n=_RW_LIMIT) if len(_rw_df) >= _RW_LIMIT else '', wi_t('recent.footer'),
                                        wi_t('recent.not_shown', n=_rw_hidden) if _rw_hidden else ''] if x), _RW_JS))
display(HTML(wi_section(wi_t('recent.title'), wi_t('recent.count', n=len(_rw_df)), _rw_html)))
