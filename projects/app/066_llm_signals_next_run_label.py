# Cell 66: LLM signals: next run label
# type CODE, cellId c157df85-27c9-400b-9f1f-43d7b56e0b76
# app tab: Overview

# The line above the "Request analysis" button. A request waiting or running: the button only re-reads the status, and the line says so. Otherwise about how long until results
# would be ready if requested now: the usual length of a run the app starts itself, or, without the secret HEX_RUN_TOKEN, the time to the next scheduled run plus the usual run length.
# Counted in the viewer's browser so it stays right while the page is open (Ruben, 2026-12-03: "X minutes from now", not a UTC clock time). Without scripts it shows the Pacific time.
import json
# The ETA template goes into the script as a JavaScript string; the browser fills {m} and picks the {m|one|many} word the way wi_t does.
_wi_nl_eta = json.dumps(wi_t('request.eta')).replace('</', '<\\/')
_wi_nl_js = """(function(){var mins=%s,eta=%s;function f(){var n=new Date(),best=null;for(var h=0;h<3;h++){for(var i=0;i<mins.length;i++){
var t=new Date(Date.UTC(n.getUTCFullYear(),n.getUTCMonth(),n.getUTCDate(),n.getUTCHours()+h,mins[i]));if(t>n&&(best===null||t<best))best=t;}}
var m=Math.max(1,Math.round((best-n)/60000))+%d;var el=document.getElementById('wi-next-run');if(el)el.textContent=eta.replace(/\\{m\\|([^|{}]*)\\|([^|{}]*)\\}/g,m===1?'$1':'$2').split('{m}').join(m);}
f();setInterval(f,15000);})();""" % (list(WI_SCHEDULE_MINUTES), _wi_nl_eta, WI_RUN_MINUTES)
_wi_nl_div = '<div style="font-family:sans-serif;font-size:13px;color:#6b7280;padding:0 0 2px 0">%s</div>'
if _wi_rs_v(_wi_rs_row, 'req_status') in ('pending', 'running'):
    display(HTML(_wi_nl_div % wi_t('request.press_to_check')))
elif _wi_rs_work(wi_request_days) == 0:      # nothing to queue for this window: say so where the ETA would be
    display(HTML(_wi_nl_div % wi_t('request.no_work_window')))
elif wi_dispatch_on:
    display(HTML(_wi_nl_div % wi_t('request.eta', m=WI_DISPATCH_MINUTES)))
else:
    display(HTML('<div id="wi-next-run" style="font-family:sans-serif;font-size:13px;color:#6b7280;padding:0 0 2px 0">%s</div><script>%s</script>'
                 % (wi_t('request.next_run', clock=_wi_rs_clock(_wi_rs_next_run(_wi_rs_ts(pd.Timestamp.now(tz='UTC'))))), _wi_nl_js)))
