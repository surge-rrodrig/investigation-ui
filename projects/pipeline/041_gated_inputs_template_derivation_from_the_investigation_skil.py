# Cell 41: GATED_INPUTS (template derivation, from the investigation skill)
# type CODE, cellId 2f7c9b1e-4a6d-4c3f-9e85-1d0b7a6c5e01

# GATED INPUTS (parity item 10; the skill's step 0 template derivation). For each project of the analysed workers: the material a worker must see before the work can be done,
# each with its anchor class: agent-output (a model or agent item that runs during the task), download (a file link in task data or written into an instruction item),
# inline (a task-data file the page itself shows), link-click (a non-file link). The skill's template_anchors.py is embedded unchanged (zlib + base64, with net_backoff.py) and its
# derive_from_payloads() does the work; this cell only builds the payload it expects from the warehouse (ITEMS, ITEM_TYPES, PROJECTS, TASKS) instead of the platform API.
# Differences from the skill, all stated in NOTES: item types come from ITEM_TYPES.DATA_FIELD and are mapped to the API's names; "first task data" is the project's earliest task;
# the page template is PROJECTS.FIELDS_TEXT plus the item texts (the API's fields_template is not in the warehouse), which can only move a file from download to the weaker inline class.
# Tables: GATED_INPUTS (one row per gated input) and TEMPLATE_DERIVATION (one row per project: status, counts, duplicate orders, notes). Runs on idle runs too: the run's
# projects first, then up to GI_BACKFILL_PER_RUN projects in scope that have no row for this version. Never fails the run.
import base64 as _gi_b64, zlib as _gi_zlib, os as _gi_os, sys as _gi_sys, tempfile as _gi_tempfile, importlib as _gi_importlib, json as _gi_json, re as _gi_re
_gi_dep = wi_done_datadog        # runs after the Datadog step, so an analysis is never delayed by it
GI_VERSION = 'v1'
GI_BACKFILL_PER_RUN = 120
_GI_FILES = {
    'net_backoff.py': '''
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
''',
    'template_anchors.py': '''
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
'''
}
# ITEM_TYPES.DATA_FIELD -> the type name the platform API returns (the names template_anchors.py classifies). A data field not listed is passed through as it is.
_GI_TYPE = {'fr': 'free_response', 'mc': 'multiple_choice', 'cb': 'checkbox', 'rank': 'ranking', 'tree': 'tree_selection', 'ner': 'text_tagging', 'file': 'file_upload',
            'model': 'ai_generation', 'multi_api_call': 'multi_ai_generation'}

def _gi_json_of(x, default):
    if isinstance(x, (dict, list)):
        return x
    try:
        v = _gi_json.loads(x) if isinstance(x, str) and x else default
        return v if isinstance(v, type(default)) else default
    except Exception:
        return default

def _gi_none(x):
    return None if x is None or x != x else x      # NaN -> None

def _gi_payload(items, fields_text, task_data):
    """items: list of dicts with the ITEMS columns (upper-case keys) plus DATA_FIELD. Returns (tpl, proj) in the shape template_anchors.derive_from_payloads reads."""
    qs = []
    for r in sorted(items, key=lambda r: (r.get('ORDER') if _gi_none(r.get('ORDER')) is not None else 1e9)):
        df = str(_gi_none(r.get('DATA_FIELD')) or '').lower()
        o = _gi_none(r.get('ORDER'))
        qs.append({'id': r.get('ID'), 'order': int(o) if o is not None else None, 'label': _gi_none(r.get('LABEL')) or '', 'text': _gi_none(r.get('TEXT')) or '',
                   'type': _GI_TYPE.get(df, df), 'is_copy_paste_log': bool(_gi_none(r.get('IS_COPY_PASTE_LOG'))),
                   'advanced_options': _gi_json_of(_gi_none(r.get('ADVANCED_OPTIONS')), {}), 'preexisting_annotations': _gi_none(r.get('PREEXISTING_ANNOTATIONS')) or None,
                   'use_for_rlhf_editing': bool(_gi_none(r.get('USE_FOR_RLHF_EDITING'))), 'required': bool(_gi_none(r.get('REQUIRED')))})
    tpl = {'questions': qs, 'first_task_data': task_data or {}, 'fields_template': (fields_text or '') + '\n' + '\n'.join(q['text'] for q in qs)}
    return tpl, {'fields_text': fields_text or ''}

def _gi_rows(pid, res, n_items, extra_notes):
    """Table rows from the skill's result. An input whose order is shared by several items (list or carousel clones) is marked ambiguous: its order must not be used as an anchor."""
    dup = set(res.get('duplicate_orders') or [])
    g = [{'project_id': pid, 'item_id': x.get('item_id'), 'item_order': x.get('order'), 'item': str(x.get('item') or '')[:300], 'item_type': x.get('type'), 'anchor': x.get('anchor'),
          'url': x.get('url'), 'note': x.get('note'), 'ambiguous_order': x.get('order') in dup if x.get('order') is not None else False} for x in res.get('gated_inputs') or []]
    n = lambda a: sum(1 for x in g if x['anchor'] == a)
    notes = [str(x) for x in (res.get('notes') or []) if not str(x).startswith(('no instructions text', 'NO copy/paste-log', 'app-filled fields', 'copy buttons', 'paste-disabled'))] + extra_notes
    d = {'project_id': pid, 'status': res.get('status'), 'items_n': n_items, 'gated_n': len(g), 'agent_output_n': n('agent-output'), 'download_n': n('download'), 'link_click_n': n('link-click'),
         'inline_n': n('inline'), 'duplicate_orders': _gi_json.dumps(sorted(dup)), 'unrecognized_types': ', '.join(sorted(set(res.get('unrecognized_types') or []))), 'notes': ' | '.join(notes)[:4000]}
    return g, d

_gi_report = {'projects': 0, 'gated': 0, 'errors': 0}
try:
    _gi_dir = _gi_tempfile.mkdtemp(prefix='wi_gi_tools_')
    for _gi_n, _gi_b in _GI_FILES.items():
        with open(_gi_os.path.join(_gi_dir, _gi_n), 'wb') as _gi_fh:
            _gi_fh.write(_gi_zlib.decompress(_gi_b64.b64decode(''.join(_gi_b.split()))))
    if _gi_dir not in _gi_sys.path:
        _gi_sys.path.append(_gi_dir)      # appended: the Datadog tools' own net_backoff, if loaded, stays first
    wi_template_anchors = _gi_importlib.import_module('template_anchors')
    _GI_S = WI_SCHEMA
    _GI_G_COLS = 'PROJECT_ID, ITEM_ID, ITEM_ORDER, ITEM, ITEM_TYPE, ANCHOR, URL, NOTE, AMBIGUOUS_ORDER, VERSION, DERIVED_AT'
    _GI_D_COLS = 'PROJECT_ID, STATUS, ITEMS_N, GATED_N, AGENT_OUTPUT_N, DOWNLOAD_N, LINK_CLICK_N, INLINE_N, DUPLICATE_ORDERS, UNRECOGNIZED_TYPES, NOTES, VERSION, DERIVED_AT'
    wi_dc.query("CREATE TABLE IF NOT EXISTS %s.GATED_INPUTS (PROJECT_ID STRING, ITEM_ID STRING, ITEM_ORDER NUMBER, ITEM STRING, ITEM_TYPE STRING, ANCHOR STRING, URL STRING, NOTE STRING, "
                "AMBIGUOUS_ORDER BOOLEAN, VERSION STRING, DERIVED_AT TIMESTAMP_NTZ)" % _GI_S)
    wi_dc.query("CREATE TABLE IF NOT EXISTS %s.TEMPLATE_DERIVATION (PROJECT_ID STRING, STATUS STRING, ITEMS_N NUMBER, GATED_N NUMBER, AGENT_OUTPUT_N NUMBER, DOWNLOAD_N NUMBER, LINK_CLICK_N NUMBER, "
                "INLINE_N NUMBER, DUPLICATE_ORDERS STRING, UNRECOGNIZED_TYPES STRING, NOTES STRING, VERSION STRING, DERIVED_AT TIMESTAMP_NTZ)" % _GI_S)
    # the run's projects first (always re-derived: the template may have changed), then projects in scope with no row for this version
    _gi_now = wi_dc.query("SELECT DISTINCT PROJECT_ID FROM %s.RESP_SCOPE WHERE EUID IN (%s)" % (_GI_S, WI_EU_LIST))['PROJECT_ID'].tolist() if (WI_EU_LIST or '').strip() else []
    _gi_back = wi_dc.query("SELECT DISTINCT s.PROJECT_ID FROM %s.RESP_SCOPE s WHERE s.PROJECT_ID NOT IN (SELECT PROJECT_ID FROM %s.TEMPLATE_DERIVATION WHERE VERSION = %s) ORDER BY 1 LIMIT %d"
                           % (_GI_S, _GI_S, wi_sqlstr(GI_VERSION), GI_BACKFILL_PER_RUN))['PROJECT_ID'].tolist()
    _gi_pids = list(dict.fromkeys([str(p) for p in _gi_now] + [str(p) for p in _gi_back]))
    for _gi_i in range(0, len(_gi_pids), 10):
        _gi_chunk = _gi_pids[_gi_i:_gi_i + 10]
        _gi_in = ', '.join(wi_sqlstr(p) for p in _gi_chunk)
        _gi_items = wi_dc.query("SELECT i.PROJECT_ID, i.ID, i.\"ORDER\", i.LABEL, LEFT(i.TEXT, 200000) AS TEXT, t.DATA_FIELD, COALESCE(i.IS_COPY_PASTE_LOG, FALSE) AS IS_COPY_PASTE_LOG, "
                                "TO_VARCHAR(i.ADVANCED_OPTIONS) AS ADVANCED_OPTIONS, i.PREEXISTING_ANNOTATIONS, COALESCE(i.USE_FOR_RLHF_EDITING, FALSE) AS USE_FOR_RLHF_EDITING, COALESCE(i.REQUIRED, FALSE) AS REQUIRED "
                                "FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.ITEMS i LEFT JOIN FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.ITEM_TYPES t ON t.ID = i.ITEM_TYPE_ID "
                                "WHERE i.PROJECT_ID IN (%s) AND i.DELETED_AT IS NULL AND NOT COALESCE(i._FIVETRAN_DELETED, FALSE)" % _gi_in)
        _gi_items.columns = [str(c).upper() for c in _gi_items.columns]
        _gi_proj = wi_dc.query("SELECT p.ID AS PROJECT_ID, LEFT(p.FIELDS_TEXT, 1000000) AS FIELDS_TEXT, LENGTH(p.FIELDS_TEXT) AS FIELDS_LEN FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.PROJECTS p WHERE p.ID IN (%s)" % _gi_in)
        _gi_proj.columns = [str(c).upper() for c in _gi_proj.columns]
        _gi_task = wi_dc.query("SELECT t.PROJECT_ID, LEFT(TO_VARCHAR(t.DATA), 400000) AS DATA, LENGTH(TO_VARCHAR(t.DATA)) AS DATA_LEN FROM FIVETRAN_DATABASE.POSTGRES_RDS_PUBLIC.TASKS t "
                               "WHERE t.PROJECT_ID IN (%s) AND t.DELETED_AT IS NULL AND NOT COALESCE(t._FIVETRAN_DELETED, FALSE) QUALIFY ROW_NUMBER() OVER (PARTITION BY t.PROJECT_ID ORDER BY t.CREATED_AT, t.ID) = 1" % _gi_in)
        _gi_task.columns = [str(c).upper() for c in _gi_task.columns]
        _gi_g_all, _gi_d_all = [], []
        for _gi_pid in _gi_chunk:
            try:
                _gi_it = _gi_items[_gi_items['PROJECT_ID'] == _gi_pid].to_dict('records')
                _gi_pr = _gi_proj[_gi_proj['PROJECT_ID'] == _gi_pid].to_dict('records')
                _gi_tk = _gi_task[_gi_task['PROJECT_ID'] == _gi_pid].to_dict('records')
                _gi_extra = []
                if not _gi_it:      # the skill's conservative default: nothing readable -> UNRESOLVED, no gated inputs, never a guess
                    _gi_g, _gi_d = _gi_rows(_gi_pid, {'status': 'UNRESOLVED', 'gated_inputs': [], 'notes': ['no items found for the project in the warehouse']}, 0, [])
                else:
                    _gi_td = _gi_json_of(_gi_tk[0]['DATA'], {}) if _gi_tk else {}
                    if not _gi_tk:
                        _gi_extra.append('no task found: task-data inputs not derived')
                    elif not _gi_td and (_gi_none(_gi_tk[0].get('DATA_LEN')) or 0) > 400000:
                        _gi_extra.append('first task data over 400,000 characters, not read: task-data inputs not derived')
                    _gi_ft = (_gi_none(_gi_pr[0]['FIELDS_TEXT']) or '') if _gi_pr else ''
                    if _gi_pr and (_gi_none(_gi_pr[0].get('FIELDS_LEN')) or 0) > 1000000:
                        _gi_extra.append('instructions text cut at 1,000,000 characters')
                    _gi_tpl, _gi_pj = _gi_payload(_gi_it, _gi_ft, _gi_td)
                    _gi_g, _gi_d = _gi_rows(_gi_pid, wi_template_anchors.derive_from_payloads(_gi_tpl, _gi_pj), len(_gi_it), _gi_extra)
            except Exception as _gi_e:
                _gi_report['errors'] += 1
                _gi_g, _gi_d = _gi_rows(_gi_pid, {'status': 'UNRESOLVED', 'gated_inputs': [], 'notes': ['derivation failed: ' + repr(_gi_e)[:300]]}, 0, [])
            _gi_g_all.extend(_gi_g); _gi_d_all.append(_gi_d)
        wi_dc.query("DELETE FROM %s.GATED_INPUTS WHERE PROJECT_ID IN (%s)" % (_GI_S, _gi_in))
        wi_dc.query("DELETE FROM %s.TEMPLATE_DERIVATION WHERE PROJECT_ID IN (%s)" % (_GI_S, _gi_in))
        if _gi_g_all:
            wi_insert_json('GATED_INPUTS', _GI_G_COLS, "f.value:project_id::string, f.value:item_id::string, f.value:item_order::number, f.value:item::string, f.value:item_type::string, f.value:anchor::string, "
                           "f.value:url::string, f.value:note::string, f.value:ambiguous_order::boolean, %s, CURRENT_TIMESTAMP()::timestamp_ntz" % wi_sqlstr(GI_VERSION), _gi_g_all)
        wi_insert_json('TEMPLATE_DERIVATION', _GI_D_COLS, "f.value:project_id::string, f.value:status::string, f.value:items_n::number, f.value:gated_n::number, f.value:agent_output_n::number, f.value:download_n::number, "
                       "f.value:link_click_n::number, f.value:inline_n::number, f.value:duplicate_orders::string, f.value:unrecognized_types::string, f.value:notes::string, %s, CURRENT_TIMESTAMP()::timestamp_ntz" % wi_sqlstr(GI_VERSION), _gi_d_all)
        _gi_report['projects'] += len(_gi_chunk); _gi_report['gated'] += len(_gi_g_all)
except Exception as _gi_e2:
    _gi_report['fatal'] = repr(_gi_e2)[:500]
print('gated inputs:', _gi_report)
wi_done_gated = RUN_ID
