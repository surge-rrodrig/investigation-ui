"""Local smoke test of the code cells with made-up rows: python3 test_local.py sw-new.yaml out.html"""
import sys, types, yaml
import pandas as pd
d = yaml.safe_load(open(sys.argv[1]))
C = {c['cellLabel']: c for c in d['cells']}
shown = []
ipd = types.ModuleType('IPython.display'); ipd.HTML = lambda x: x; ipd.display = lambda x: shown.append(x)
ip = types.ModuleType('IPython'); ip.display = ipd
sys.modules['IPython'] = ip; sys.modules['IPython.display'] = ipd
sys.modules['hextoolkit'] = types.ModuleType('hextoolkit')
NEXT = '--next' in sys.argv
ns = {'sw_ids_text': sys.argv[3] if len(sys.argv) > 3 else '', 'sw_window': None, 'sw_page_size': None, 'sw_prev_top': False, 'sw_next_top': NEXT, 'sw_prev_bottom': False, 'sw_next_bottom': False, 'sw_request_btn': False, 'sw_refresh_btn': False}
def run(label):
    exec(compile(C[label]['config']['source'], label, 'exec'), ns)
import os
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'projects', 'wording', '001_wording.py')).read(), 'Wording', 'exec'), ns)   # the Wording component (projects/sync.py keeps this copy)
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'projects', 'settings', '001_settings.py')).read(), 'Settings', 'exec'), ns)   # the Settings component (same)
for l in ('Page position state', 'Typed worker IDs and dropdown options'):
    run(l)
U1, U2 = 'a8ea8109-50e0-400d-b600-ba570ee10a93', '8ce13213-7034-4be0-982b-ce58efd6376b'
ns['sw_list_q'] = pd.DataFrame([{'euid': 'GEZRATY4XQ6K', 'user_id': U1, 'list_rank': 2, 'z_avg': 4.6, 'n_responses': 17, 'cleared': False},
                                {'euid': 'Z2WEWMVWFTXE', 'user_id': U2, 'list_rank': 4, 'z_avg': 4.4, 'n_responses': 8, 'cleared': False}])
for l in ('Worker list: order and pages', 'Worker list: this page', 'Request analysis: write the requests'):
    run(l)
now = pd.Timestamp('2026-12-10 13:00:00')
ns['sw_status_q'] = pd.DataFrame([{'euid': 'GEZRATY4XQ6K', 'req_status': 'done', 'requested_at': now, 'started_at': now, 'finished_at': now, 'note': None, 'error': None, 'window_start': None, 'window_end': None,
                                   'covered_from_date': '2026-11-11', 'covered_to_date': '2026-12-10', 'analyzed_at': now, 'tasks_in_scope': 4},
                                  {'euid': 'Z2WEWMVWFTXE', 'req_status': 'running', 'requested_at': now, 'started_at': now, 'finished_at': pd.NaT, 'note': None, 'error': None, 'window_start': None, 'window_end': None,
                                   'covered_from_date': None, 'covered_to_date': None, 'analyzed_at': pd.NaT, 'tasks_in_scope': None}])
ns['sw_version_q'] = pd.DataFrame([{'v': '2026-12-10 13:00:00.000'}])
run('Data version key')
ns['sw_identity'] = pd.DataFrame([{'user_id': U1, 'euid': 'GEZRATY4XQ6K', 'first_name': 'Ann', 'last_name': 'Example', 'approval_status': 'approved', 'soft_banned': False, 'cohort_group': 'G', 'cohort': 'C',
                                   'approved_for_work_at': now, 'site_blocked_at': pd.NaT, 'signup_country': 'US', 'idv_country': 'US', 'last_signin_country': 'CA'}])
ns['sw_ai_scores'] = pd.DataFrame([{'user_id': U1, 'n': 17, 'n_responses': 17, 'n_submitted': 40, 'z_avg': 4.6, 'z_median': 4.1, 'n_21': 15, 'n_3': 12},
                                   {'user_id': U2, 'n': 0, 'n_responses': 0, 'n_submitted': 3, 'z_avg': None, 'z_median': None, 'n_21': 0, 'n_3': 0}])
ns['sw_project_scores'] = pd.DataFrame([{'user_id': U1, 'euid': 'EUID1', 'project_id': 'p1', 'project_name': 'Project <One>', 'scored': 9, 'flagged': 8, 'very_likely': 6, 'first3_n': 3, 'first3_flagged': 3, 'z_avg': 4.9, 'last_at': now},
                                        {'user_id': U1, 'project_id': 'p2', 'project_name': 'Project Two', 'scored': 8, 'flagged': 1, 'very_likely': 0, 'first3_n': 3, 'first3_flagged': 0, 'z_avg': 1.0, 'last_at': now}])
ns['sw_admin_actions'] = pd.DataFrame([{'user_id': U1, 'event_at': now, 'category': 'Note', 'action_code': 'note', 'reason_code': None, 'admin_reason': False, 'reason': None, 'flag_name': None, 'flag_polarity': None,
                                        'flag_method': None, 'actor_euid': 'X', 'actor_name': 'Sam', 'project_name': None, 'detail': 'Suspected LLM use, see https://x.slack.com/a'},
                                       {'user_id': U1, 'event_at': now, 'category': 'Enforcement', 'action_code': 'project_block', 'reason_code': 7, 'admin_reason': True, 'reason': 'LLM cheating', 'flag_name': None,
                                        'flag_polarity': None, 'flag_method': None, 'actor_euid': 'X', 'actor_name': 'Sam', 'project_name': 'Project One', 'detail': ''}])
ns['sw_teams'] = pd.DataFrame([{'user_id': U1, 'qualification_id': 'q', 'team_name': 'LLM Detector - High', 'kind': 'detector_high', 'added_at': now}])
ns['sw_platform_flags'] = pd.DataFrame([{'user_id': U1, 'autotyper_n': 2, 'autotyper_last': now, 'ai_agent_n': 1, 'ai_agent_last': now}])
ns['sw_agent_inputs'] = pd.DataFrame([{'user_id': U1, 'agent_n': 1, 'driven_n': 1, 'driven_events': 12, 'driven_last': now}])
ns['sw_activity'] = pd.DataFrame([{'user_id': U1, 'pending_usd': 1234.5, 'earned_usd': 4321.0, 'last_work_at': pd.Timestamp('2026-12-07 10:00:00')}])
ns['sw_input_ratios'] = pd.DataFrame([{'user_id': U1, 'responses_in_window': 40, 'responses_with_both_keys': 30, 'untrusted_ratio': 0.6, 'untrusted_exceeds_total': 0, 'responses_with_key': 30, 'responses_with_paste': 20, 'paste_ratio': 0.66}])
ev = {'euid': 'GEZRATY4XQ6K', 'tier': 1, 'tier_label': 'Pasted from ChatGPT', 'category': 'ai_use', 'kind': 'paste_mark', 'project_id': 'p1', 'project_name': 'Project One', 'task_id': 't1', 'task_response_id': 'r1',
      'field_label': 'answer', 'event_at': now, 'quote': 'Certainly! Here is', 'why': 'why', 'text_length': 900, 'review_link': 'https://app.surgehq.ai/x', 'field_length': 1000, 'rule_text_changed': False, 'item_id': 'i',
      'weight': None, 'detail': None, 'label_key': None, 'text_key': None, 'quote_key': None, 'text_args': None}
ns['sw_recent_work_q'] = pd.DataFrame([{'user_id': U1, 'hidden': 2, 'response_id': 'r%d' % i, 'project_id': 'p1', 'project_name': 'Project <One>', 'submitted_at': now - pd.Timedelta(days=i)} for i in range(8)])
ns['sw_recent_time'] = pd.DataFrame([{'user_id': U1, 'day': (now - pd.Timedelta(days=1)).date(), 'project_id': 'p1', 'project_name': 'Project <One>', 'minutes': 95.0, 'reports': 2}])
ns['sw_owners'] = pd.DataFrame([{'euid': 'GEZRATY4XQ6K', 'project_id': 'p1', 'owner_name': 'Pat Owner', 'hits': 2, 'ai_hits': 1}])
ns['sw_dd_worker'] = pd.DataFrame(columns=['euid', 'status', 'flags'])
ns['sw_dd_replay'] = pd.DataFrame(columns=['euid', 'view_id', 'flags'])
ns['sw_evidence'] = pd.DataFrame([ev, dict(ev, tier=2, category='time_inflation', kind='time_report', tier_label='Time report longer than the task window', task_id='t2', field_label=None),
                                  dict(ev, tier=3, tier_label='Needs a look', task_id='t3')])
ns['sw_scope'] = pd.DataFrame([{'euid': 'Z2WEWMVWFTXE', 'tasks': 7, 'projects': 1, 'set_aside_rows': 0, 'window_start': now, 'window_end': now, 'last_run_at': now, 'tasks_with_text': 7, 'tasks_reviewed': 0, 'log_limit_hits': 0, 'time_reports': 0, 'unchecked': None},
                               {'euid': 'GEZRATY4XQ6K', 'tasks': 4, 'projects': 2, 'set_aside_rows': 0, 'window_start': now, 'window_end': now, 'last_run_at': now, 'tasks_with_text': 4, 'tasks_reviewed': 2,
                                'log_limit_hits': 0, 'time_reports': 3, 'unchecked': None}])
ns['sw_style'] = pd.DataFrame(columns=['euid', 'typed_n', 'pasted_n', 'typed_special_n', 'pasted_special_n', 'typed_slips_per_k', 'pasted_slips_per_k', 'special_top'])
ns['sw_dd_tasks'] = pd.DataFrame([{'euid': 'GEZRATY4XQ6K', 'task_id': 't1', 'session_id': 's', 'view_id': 'v', 'has_replay': True, 'views_json': '[{"s":"s","v":"v","a":1796907600000,"d":600}]'}])
for l in ('Cards: identity and chips', 'Cards: prior verdicts', 'Cards: analysis and detector score by project', 'Cards: key numbers', 'Cards: recent work', 'Cards: evidence summary', 'Worker list: the page'):
    run(l)
html = shown[-1]
open(sys.argv[2], 'w').write('<body style="background:#0b0f19;max-width:1100px;margin:auto">' + html + '</body>')
print('ok', len(html), 'chars;', ns['sw_tokens'], ns['sw_bad_tokens'], ns['sw_position_text'], ns['sw_nav']['first'])
