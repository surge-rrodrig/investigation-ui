"""Builds the Hex project "Suspicious Workers Investigation" (2026-12-10): many workers in one list, fed by the Worker Investigation pipeline.

Usage: python3 build_app.py <fresh export of Worker Investigation> <out yaml> [<fresh export of Suspicious Workers Investigation>]

Without the third argument the output is a NEW project (import creates it). With it, the output updates that project in place (its meta and cell ids are kept).

The cards are the one-worker app's own cells, turned into functions that take one worker's rows (so the two apps draw the same thing):
  Worker Investigation: Wording   the same component import (both apps read their texts from the component; this app's own texts are its last section)
  Worker Investigation: Settings  the same component import (the WIS_ settings: windows, thresholds and limits, shared with the pipeline)
  Case header, Case header: chips -> sw_header, sw_chips
  Admin actions list              its helpers (the list itself is not shown here)
  Prior verdicts                  -> sw_prior_verdicts
  LLM signals: verdict card       -> sw_verdict_card
  Detector score by project panel -> sw_project_panel
  Admin actions, Suspicious teams (SQL) -> the same queries for a list of workers
Every replacement below asserts that the text it replaces is there exactly once, so a change in the one-worker app stops this script instead of producing a wrong cell.
After a change to those cells in the one-worker app, run this again with fresh exports and import the result.
"""
import ast, copy, os, re, sys, uuid
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
src_path, out_path = sys.argv[1], sys.argv[2]
base_path = sys.argv[3] if len(sys.argv) > 3 else None
app = yaml.safe_load(open(src_path))
A = {c['cellLabel']: c for c in app['cells'] if c.get('cellLabel')}
base = yaml.safe_load(open(base_path)) if base_path else None
B = {c['cellLabel']: c for c in base['cells'] if c.get('cellLabel')} if base else {}

def cell_file(name):
    return open(os.path.join(HERE, 'cells', name)).read().rstrip('\n')

def once(text, old, new):
    assert text.count(old) == 1, (old[:80], text.count(old))
    return text.replace(old, new)

IMPORT = re.compile(r'^(import |from \S+ import )')

def as_function(src, name, params, subs, doc):
    """A cell's source as a function: top-level imports dropped (the cell that holds the function imports them), the body indented, each given text replaced."""
    for old, new in subs:
        src = once(src, old, new)
    assert 'display(' not in src, name
    lines = [l for l in src.split('\n') if not IMPORT.match(l)]
    while lines and (not lines[0].strip() or lines[0].startswith('#')):      # the cell's own header comment
        lines.pop(0)
    return 'def %s(%s):\n    """%s"""\n%s' % (name, ', '.join(params), doc, '\n'.join(('    ' + l) if l.strip() else '' for l in lines))

# ---- cards: header and chips -----------------------------------------------------------------------------------------------------
hdr = A['Case header']['config']['source']
hdr_top, hdr_rest = hdr.split('\np = worker_identity\n')
hdr_top = '\n'.join(l for l in hdr_top.split('\n') if not IMPORT.match(l) and not l.startswith('#')).strip('\n')
cards_header = (
    '# Cards, part 1: identity strip and chips. Copied from the one-worker app\'s cells "Case header" and "Case header: chips", as functions\n'
    '# that take one worker\'s rows. Change them in the one-worker app; do not edit here.\n'
    '# sw_chips: the chips for linked accounts, referrals and IP lookups stay off in this app (their arguments are passed as None).\n'
    'import pandas as pd\nfrom html import escape\n\n' + hdr_top + '\n\n'
    + as_function('p = worker_identity\n' + hdr_rest, 'sw_header', ['worker_identity'], [('display(HTML(html))', 'return html')],
                  "Identity strip of one worker: name, EUID, status, cohort and country.") + '\n\n'
    + as_function(A['Case header: chips']['config']['source'], 'sw_chips',
                  ['untrusted_input', 'case_summary', 'paste_signals', 'ai_scores', 'platform_flags', 'ai_agent_inputs', 'linked_accounts', 'referrals', 'worker_ips', 'admin_actions', 'suspicious_teams',
                   'wi_verdict_evidence', 'wi_verdict_scope'],
                  [('display(HTML(\'<div style="font-family:sans-serif;padding:0 2px">%s</div>\' % "".join(chips)))', 'return \'<div style="font-family:sans-serif;padding:0 2px">%s</div>\' % "".join(chips)')],
                  "The chips of one worker, red first."))

# ---- cards: prior verdicts ---------------------------------------------------------------------------------------------------------
aal = A['Admin actions list']['config']['source']
aal_top = aal.split('\n_aa_df = admin_actions if admin_actions is not None else pd.DataFrame()\n')
assert len(aal_top) == 2
aal_top = '\n'.join(l for l in aal_top[0].split('\n') if not IMPORT.match(l) and not l.startswith('#')).strip('\n')
cards_prior = (
    '# Cards, part 2: prior verdicts. Copied from the one-worker app\'s cells "Admin actions list" (its helpers; the list itself is not shown here) and "Prior verdicts".\n'
    '# Change them in the one-worker app; do not edit here.\n'
    'import re\nimport re as _pv_re\nimport pandas as pd\nfrom html import escape\n\n' + aal_top + '\n\n'
    + as_function(A['Prior verdicts']['config']['source'], 'sw_prior_verdicts', ['_aa_ev', 'suspicious_teams'], [('display(HTML(_pv_html))', 'return _pv_html')],
                  "Prior verdicts of one worker: _aa_ev is the main list _aa_events() returns for the worker's admin actions."))

# ---- cards: analysis and detector score by project ------------------------------------------------------------------------------------
cards_analysis = (
    '# Cards, part 3: the analysis (hits by category) and the detector score by project. Copied from the one-worker app\'s cells "LLM signals: verdict card" and\n'
    '# "Detector score by project panel". Change them in the one-worker app; do not edit here.\n'
    'import json\nimport re\nimport pandas as pd\nfrom html import escape\n\n'
    + as_function(A['LLM signals: verdict card']['config']['source'], 'sw_verdict_card', ['wi_verdict_evidence', 'wi_verdict_scope', 'wi_style', 'wi_dd_tasks'],
                  [("display(HTML(''.join(_vc_html)))", "return ''.join(_vc_html)")],
                  "The analysis of one worker; '' when the worker has not been analyzed.") + '\n\n'
    + as_function(A['Detector score by project panel']['config']['source'], 'sw_project_panel', ['project_scores'],
                  [("    display(HTML('<details style=\"background:#1f2937;border:1px solid #374151;border-radius:8px;padding:14px 18px;font-family:sans-serif;color:#f9fafb\">'",
                    "    return ('<details style=\"background:#1f2937;border:1px solid #374151;border-radius:8px;padding:14px 18px;font-family:sans-serif;color:#f9fafb\">'"),
                   ("'%s%s</details>' % (_ps_head, wi_t('projscore.title', n=_PS_MIN), _ps_table(_ps_hit) if len(_ps_hit) else '', _ps_more)))",
                    "'%s%s</details>' % (_ps_head, wi_t('projscore.title', n=_PS_MIN), _ps_table(_ps_hit) if len(_ps_hit) else '', _ps_more))"),
                   ("    display(HTML(''))      #", "    return ''      #")],
                  "Detector score by project of one worker, collapsed."))

# ---- cards: recent work ----------------------------------------------------------------------------------------------------------------
cards_recent = (
    '# Cards, part 4: recent work (Ruben, 2026-12-10), collapsed. Copied from the one-worker app\'s cell "Recent work list".\n'
    '# Change it in the one-worker app; do not edit here. The list cell gives each worker\'s copy its own element ids (the paging script finds its days by id).\n'
    'import json\nimport pandas as pd\nfrom html import escape\n\n'
    + as_function(A['Recent work list']['config']['source'], 'sw_recent_work', ['recent_work', 'recent_time'],
                  [("display(HTML(wi_section(wi_t('recent.title'), wi_t('recent.count', n=len(_rw_df)), _rw_html)))",
                    "return wi_section(wi_t('recent.title'), wi_t('recent.count', n=len(_rw_df)), _rw_html)")],
                  "Recent work of one worker (submitted responses and time reports of the last 30 days), collapsed."))

# ---- cards: evidence summary ----------------------------------------------------------------------------------------------------------
cards_summary = (
    '# Cards, part 5: the evidence summary (Ruben, 2026-12-10), collapsed, with its "Copy as" buttons. Copied from the one-worker app\'s cell "Evidence summary".\n'
    '# Change it in the one-worker app; do not edit here. The list cell gives each worker\'s copy its own element ids.\n'
    '# Linked accounts and referrals are not loaded in this app, so the summary has no line for them.\n'
    'import re\nimport json\nimport pandas as pd\nfrom html import escape\n\n'
    + as_function(A['Evidence summary']['config']['source'], 'sw_evidence_summary',
                  ['wi_verdict_evidence', 'wi_verdict_scope', 'ai_scores', 'project_scores', 'paste_signals', 'untrusted_input', 'platform_flags', 'ai_agent_inputs', 'suspicious_teams',
                   'linked_accounts', 'referrals', 'admin_actions', 'worker_profile', 'earnings_summary', 'wi_evidence_owners', 'wi_dd_worker', 'wi_dd_replay'],
                  [("_es_df(globals().get('wi_dd_worker')), _es_df(globals().get('wi_dd_replay'))", "_es_df(wi_dd_worker), _es_df(wi_dd_replay)"),
                   ("    display(HTML(\n        '<details style=", "    return (\n        '<details style="),
                   ("_es_js(wi_t('summary.copy.name_plain')))))", "_es_js(wi_t('summary.copy.name_plain'))))"),
                   ("    display(HTML(''))      #", "    return ''      #")],
                  "Evidence summary of one worker, collapsed; '' when there is no red flag to list."))

# ---- SQL taken from the one-worker app, for a list of workers ------------------------------------------------------------------------
ONE = "= (select coalesce(max(id), trim({{ worker_id }})) from fivetran_database.postgres_rds_public.users where id = trim({{ worker_id }}) or euid = upper(trim({{ worker_id }})))"
MANY = "in ({{ sw_user_ids | array }})"
aa = A['Admin actions']['config']['source']
assert aa.count(ONE) == 3
aa = aa.replace(ONE, MANY)
aa = once(aa, "  select q.created_at as event_at,", "  select q.user_id as user_id, q.created_at as event_at,")
aa = once(aa, "  select a.created_at as event_at,", "  select a.worker_id as user_id, a.created_at as event_at,")
aa = once(aa, "  select c.created_at as event_at,", "  select c.worker_id as user_id, c.created_at as event_at,")
aa = once(aa, 'select event_at as "event_at",', 'select user_id as "user_id", event_at as "event_at",')
aa = once(aa, "order by event_at desc\nlimit {{ WIS_ADMIN_ACTIONS_MAX_ROWS }}", "qualify row_number() over (partition by user_id order by event_at desc) <= {{ WIS_ADMIN_ACTIONS_MAX_ROWS }}\norder by user_id, event_at desc")
aa = "-- Admin actions of every worker on the page: the one-worker app's \"Admin actions\" query for a list of workers.\n" + aa
tm = A['Suspicious teams']['config']['source']
tm = once(tm, "uq.user_id " + ONE, "uq.user_id " + MANY)
tm = once(tm, "  select q.id, q.name, uq.created_at,", "  select uq.user_id, q.id, q.name, uq.created_at,")
tm = once(tm, "  select id, name, created_at, case", "  select user_id, id, name, created_at, case")
tm = once(tm, 'select id as "qualification_id",', 'select user_id as "user_id", id as "qualification_id",')
tm = once(tm, "order by decode(kind,", "order by user_id, decode(kind,")
tm = "-- Team memberships of every worker on the page: the one-worker app's \"Suspicious teams\" query for a list of workers.\n" + tm

# ---- cells ----------------------------------------------------------------------------------------------------------------------------
SQL_TEMPLATE = copy.deepcopy(A['Worker identity']['config'])
def cid(label):
    return B[label]['cellId'] if label in B else str(uuid.uuid5(uuid.UUID('6f0e5c1e-2a57-4d0b-9a57-5b3d5d7a1c10'), label))
def component_import(label):
    """A component (Wording, Settings), at the version the one-worker app imports. A new version needs a new import cell: Hex does not refresh the cells of an existing one."""
    comp = copy.deepcopy(A[label]['config'])
    c = {'cellType': 'COMPONENT_IMPORT', 'cellLabel': label, 'config': comp}
    if label in B and B[label]['config'] == comp:
        c['cellId'] = B[label]['cellId']
    return c
def code(label, source):
    return {'cellId': cid(label), 'cellLabel': label, 'cellType': 'CODE', 'config': {'source': source}}
def sql(label, out, source):
    cfg = copy.deepcopy(SQL_TEMPLATE)
    cfg['source'], cfg['resultVariableName'] = source, out
    if isinstance(cfg.get('tableDisplayConfig'), dict):
        cfg['tableDisplayConfig']['columnProperties'] = []
    return {'cellId': cid(label), 'cellLabel': label, 'cellType': 'SQL', 'config': cfg}
def inp(label, name, kind, default, options, out):
    if label in B:      # a default saved in Hex is kept
        saved = B[label]['config'].get('defaultValue')
        default = default if saved is None else saved
    return {'cellId': cid(label), 'cellLabel': label, 'cellType': 'INPUT', 'config': {'defaultValue': default, 'inputType': kind, 'name': name, 'options': options, 'outputType': out}}
def dropdown(label, name, df, default=None):
    return inp(label, name, 'DROPDOWN', default, {'optional': False, 'valueOptions': {'columnName': 'value', 'dfName': df, 'displayColumnName': 'label', 'variableName': "%s['value']" % df}}, 'DYNAMIC')

cells = [
    component_import('Worker Investigation: Wording'),
    component_import('Worker Investigation: Settings'),
    inp('Worker IDs (EUIDs or user IDs, separated by spaces, commas or new lines). To get back to the default list, clear the IDs and click "Refresh"', 'sw_ids_text', 'TEXT_INPUT', '', {'multiline': True}, 'STRING'),
    code('Page position state', cell_file('nav_state.py')),
    code('Typed worker IDs and dropdown options', cell_file('setup.py')),
    dropdown('Review window', 'sw_window', 'sw_window_options', 'Last 120 days'),      # default 120 days (Ruben, 2026-12-10)
    inp('Request analysis', 'sw_request_btn', 'BUTTON', False, {'icon': 'play', 'intent': 'primary', 'text': 'Request analysis'}, 'BOOLEAN'),
    inp('Refresh', 'sw_refresh_btn', 'BUTTON', False, {'icon': 'refresh', 'intent': 'none', 'text': 'Refresh'}, 'BOOLEAN'),
    dropdown('Workers per page', 'sw_page_size', 'sw_page_size_options'),
    sql('Worker list', 'sw_list_q', cell_file('list.sql')),
    code('Worker list: order and pages', cell_file('order.py')),
    inp('Previous page (top)', 'sw_prev_top', 'BUTTON', False, {'icon': 'arrow-left', 'intent': 'none', 'text': 'Previous page'}, 'BOOLEAN'),
    inp('Next page (top)', 'sw_next_top', 'BUTTON', False, {'icon': 'arrow-right', 'intent': 'none', 'text': 'Next page'}, 'BOOLEAN'),
    inp('Previous page (bottom)', 'sw_prev_bottom', 'BUTTON', False, {'icon': 'arrow-left', 'intent': 'none', 'text': 'Previous page'}, 'BOOLEAN'),
    inp('Next page (bottom)', 'sw_next_bottom', 'BUTTON', False, {'icon': 'arrow-right', 'intent': 'none', 'text': 'Next page'}, 'BOOLEAN'),
    code('Worker list: this page', cell_file('page.py')),
    code('Request analysis: write the requests', cell_file('request.py')),
    sql('Request status', 'sw_status_q', cell_file('status.sql')),
    sql('Data version', 'sw_version_q', cell_file('version.sql')),
    code('Data version key', cell_file('version_key.py')),
    sql('Worker identity', 'sw_identity', cell_file('identity.sql')),
    sql('AI detection scores', 'sw_ai_scores', cell_file('ai_scores.sql')),
    sql('Detector score by project', 'sw_project_scores', cell_file('project_scores.sql')),
    sql('Admin actions', 'sw_admin_actions', aa),
    sql('Suspicious teams', 'sw_teams', tm),
    sql('Platform flags', 'sw_platform_flags', cell_file('platform_flags.sql')),
    sql('AI agent inputs', 'sw_agent_inputs', cell_file('agent_inputs.sql')),
    sql('Untrusted input and paste signals', 'sw_input_ratios', cell_file('input_ratios.sql')),
    sql('Pending earnings and last work', 'sw_activity', cell_file('activity.sql')),
    sql('Recent work', 'sw_recent_work_q', cell_file('recent_work.sql')),
    sql('Recent work: time reports', 'sw_recent_time', cell_file('recent_time.sql')),
    sql('Analysis: evidence', 'sw_evidence', cell_file('evidence.sql')),
    sql('Evidence summary: project owners', 'sw_owners', cell_file('owners.sql')),
    sql('Datadog: worker', 'sw_dd_worker', cell_file('dd_worker.sql')),
    sql('Datadog: recordings read', 'sw_dd_replay', cell_file('dd_replay.sql')),
    sql('Analysis: scope', 'sw_scope', cell_file('scope.sql')),
    sql('Analysis: writing style', 'sw_style', cell_file('style.sql')),
    sql('Analysis: recordings', 'sw_dd_tasks', cell_file('dd_tasks.sql')),
    code('Cards: identity and chips', cards_header),
    code('Cards: prior verdicts', cards_prior),
    code('Cards: analysis and detector score by project', cards_analysis),
    code('Cards: key numbers', cell_file('hits.py')),
    code('Cards: recent work', cards_recent),
    code('Cards: evidence summary', cards_summary),
    code('Worker list: the page', cell_file('render.py')),
]

# ---- checks: every code cell parses; a top-level name is defined in one cell only (imports aside) ---------------------------------------
owner = {}
for c in cells:
    if c['cellType'] != 'CODE':
        continue
    tree = ast.parse(c['config']['source'])
    names = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.For)):
            for t in ([node.target] if not isinstance(node, ast.Assign) else node.targets):
                if isinstance(t, (ast.Subscript, ast.Attribute)):      # d['k'] = ... changes an object, it does not define a name
                    continue
                for n in ast.walk(t):
                    if isinstance(n, ast.Name):
                        names.add(n.id)
    for n in names:
        assert n not in owner, 'name %s is defined in "%s" and "%s"' % (n, owner[n], c['cellLabel'])
        owner[n] = c['cellLabel']
for c in cells:
    if c['cellType'] == 'INPUT':
        assert c['config']['name'] not in owner, c['config']['name']

# ---- app layout -----------------------------------------------------------------------------------------------------------------------
ID = {c['cellLabel']: c['cellId'] for c in cells if 'cellId' in c}
def el(label, show_label):
    return {'cellId': ID[label], 'explorable': None, 'height': None, 'hideOutput': False, 'sharedFilterId': None, 'showLabel': show_label, 'showSource': False, 'type': 'CELL'}
def row(*cols):
    return {'columns': [{'elements': [el(label, show)], 'start': a, 'end': b} for label, show, a, b in cols]}
layout = {'fullWidth': False, 'tabs': [{'name': 'Overview', 'rows': [
    row(('Worker IDs (EUIDs or user IDs, separated by spaces, commas or new lines). To get back to the default list, clear the IDs and click "Refresh"', True, 0, 120)),
    # No labels on these controls (2026-12-10): a labeled dropdown sits lower than a button, and each value says what it is ("Last 30 days", "5 per page", "Workers 1 to 5 of 50").
    # Two groups (Ruben, 2026-12-10): the analysis of the pasted IDs (window, request, refresh to check for results), then the controls of the list below (previous / next page, page size). The page buttons are repeated under the list.
    # Which workers are shown ("Workers 6 to 10 of 50") is written by the list cell itself, above and below the workers: two separate cells for that line did not both update on a press.
    row(('Review window', False, 0, 24), ('Request analysis', False, 24, 48), ('Refresh', False, 48, 66)),
    row(('Previous page (top)', False, 0, 24), ('Next page (top)', False, 24, 48), ('Workers per page', False, 48, 72)),
    row(('Worker list: the page', False, 0, 120)),
    row(('Previous page (bottom)', False, 0, 24), ('Next page (bottom)', False, 24, 48)),
]}]}

meta = copy.deepcopy(base['meta']) if base else {k: v for k, v in app['meta'].items() if k not in ('projectId', 'sourceVersionId')}
if not base:
    meta['title'] = 'Suspicious Workers Investigation'
    meta['description'] = None
doc = {'schemaVersion': app['schemaVersion'], 'meta': meta,
       'projectAssets': copy.deepcopy(base['projectAssets']) if base else {'dataConnections': [], 'envVars': [], 'secrets': []},
       'sharedAssets': copy.deepcopy(base['sharedAssets'] if base else app['sharedAssets']),
       'cells': cells, 'appLayout': layout, 'sharedFilters': []}
yaml.safe_dump(doc, open(out_path, 'w'), sort_keys=False, allow_unicode=True, width=10000)
print('written', out_path, '|', len(cells), 'cells |', 'update of an existing project' if base else 'NEW project')
