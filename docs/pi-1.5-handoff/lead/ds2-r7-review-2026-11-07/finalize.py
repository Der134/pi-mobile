import hashlib
import json
import pathlib
import shutil

out = pathlib.Path(__file__).resolve().parent
delivery = out.parents[1] / 'deepseek-workers/DS2-after-lead16-R7'
state = json.loads((out / 'INPUT-VERIFY.json').read_text(encoding='utf-8'))
app = pathlib.Path(state['app'])
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
post = {name: sha(app / name) == digest for name, digest in state['post_images_match'].items()}
assert all(post.values())
supplement = out / 'supplemental'
supplement.mkdir()
source = pathlib.Path('D:/PiAndroidTemp/workspaces/DS2-direct-20261106-2311a')
copies = {}
for rel, name in [('evidence-integration-r6/logic-suite.log', 'failed-flutter-test-attempt.log'),
                  ('evidence-integration-r6/run-recovery.log', 'worker-run-recovery.log'),
                  ('evidence-integration-build/BUILD.json', 'worker-BUILD.json')]:
    p = source / rel
    q = supplement / name
    shutil.copy2(p, q)
    assert sha(p) == sha(q)
    copies[name] = {'source': str(p), 'sha256': sha(p), 'scope': 'copied worker evidence, not independently rerun'}
(out / 'SUPPLEMENT-SOURCES.json').write_text(json.dumps(copies, indent=2) + '\n', encoding='utf-8')
diagnostics = []
for name in ('matrix-events.jsonl', 'events-repeat-20261107-025933-r1.jsonl', 'events-repeat-20261107-031546-r2.jsonl'):
    raw = (delivery / 'checks' / name).read_bytes()
    rows = [json.loads(x) for x in raw.splitlines() if x.strip()]
    nav = [x['data']['details'].get('failureKind') for x in rows
           if x['type'] == 'tool_result' and x['data']['toolName'] == 'lsp_navigation']
    diagnostics.append({'name': name, 'run_id': rows[0]['run_id'], 'nonce': rows[0]['nonce'],
                        'series_id': rows[0]['series_id'], 'navigation_failure_kind': nav,
                        'contains_CRCRLF': b'\r\r\n' in raw})
record = {'product_after_images_unchanged': post,
          'independent_tests': {'orphan_review': {'exit': 1, 'red_cases': 3, 'log': 'orphan-review-red.log'},
                                'existing_four_files': {'exit': 1, 'passed': 58, 'failed': 2, 'log': 'existing-tests.log'},
                                'readiness_single_rerun': {'exit': 0, 'passed': 22, 'log': 'readiness-rerun.log'},
                                'analyze_lib': {'exit': 0, 'no_issues': 'No issues found!' in (out / 'analyze.log').read_text(), 'log': 'analyze.log'}},
          'matrix_scope': diagnostics,
          'audit_attempt_notes': ['Initial JSONL parser rejected CRCRLF blank transport lines; subsequent parser ignores blank lines and preserves original bytes.',
                                  'Initial replay expected tests not supplied by worker product patches; reviewer test-only completion now reproduces all eight after-images.'],
          'disposition': 'PARTIAL_EVIDENCE_ONLY; product cleanup rejected pending fixes; no device actions during review'}
(out / 'RESULTS.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'after_images_unchanged': len(post), 'supplemental_files': len(copies)}))
