"""Read-only source provenance and line-reference evidence; no application execution."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent.parent
LIB = WORKSPACE / 'pipocket/app/lib'
ZIP = Path('C:/Users/12648/Desktop/PiPocket-Review-Packs/PiPocket-Review-2-Code.zip')
RANGES = {
    'main.dart': [(25,45),(102,120),(144,202)],
    'layout_breakpoints.dart': [(9,20)],
    'shell_state.dart': [(14,27)],
    'ui/panes.dart': [(12,35)],
    'ui/nav.dart': [(134,148),(156,168),(211,224),(258,268)],
    'ui/primitives.dart': [(361,389)],
    'ui/engine_page.dart': [(59,64),(89,115),(130,137),(169,190),(233,259),(360,366),(381,395),
                           (454,466),(566,570),(611,643),(977,989),(1010,1042),
                           (1124,1137),(1264,1280),(1332,1338)],
    'ui/sessions_page.dart': [(21,51),(66,76),(103,131),(254,261),(330,360),(365,403),
                             (507,532),(568,615),(662,668),(717,727),(838,866),(895,908),(942,967)],
    'chat_page.dart': [(261,274),(287,299),(426,448),(460,472),(887,912),(958,984),
                       (1002,1033),(1036,1075),(1804,1821)],
    'ui/chat.dart': [(906,947),(975,985),(1000,1013)],
    'dir_picker.dart': [(23,29),(333,353)],
    'settings_page.dart': [(1127,1134)],
    'ui/mcp_page.dart': [(30,44),(66,98),(104,138),(211,226),(337,344)],
    'mcp_manager.dart': [(100,108)],
    'extension_ui_host.dart': [(26,61)],
    'engine_service.dart': [(27,45),(86,87),(158,171),(269,296),(344,346),(347,354),
                             (363,420),(432,457),(694,716),(755,783)],
    'session_manager.dart': [(39,49),(175,213),(226,231),(245,261),(375,399),(445,490)],
    'workspace_manager.dart': [(147,168),(200,215)],
}

with zipfile.ZipFile(ZIP) as archive:
    names = [n for n in archive.namelist() if n.startswith('app/lib/') and n.endswith('.dart')]
    source_hashes = {}
    for name in names:
        relative = name[len('app/lib/'):]
        source = (LIB / relative).read_bytes()
        assert source == archive.read(name), f'ZIP/workspace mismatch: {relative}'
        source_hashes[relative] = hashlib.sha256(source).hexdigest()

excerpts = []
for file, spans in RANGES.items():
    lines = (LIB / file).read_text(encoding='utf-8-sig').splitlines()
    for first, last in spans:
        excerpts.append(f'=== app/lib/{file}:{first}-{last} ===')
        excerpts.extend(f'{n}: {lines[n-1]}' for n in range(first, min(last, len(lines)) + 1))
        excerpts.append('')
(HERE / 'source-excerpts.txt').write_text('\n'.join(excerpts), encoding='utf-8')

historical = {}
for folder in ['runtime-races-2026-11-03', 'runtime-races-2026-11-03-followup']:
    data = json.loads((HERE.parent / folder / 'results.json').read_text(encoding='utf-8'))
    assert all(r['exit'] == 0 and not r['stderr'] and 'ASSERT_OK' in r['stdout'] and 'SKIP' not in r['stdout'] for r in data)
    historical[folder] = {'executions': len(data), 'sha256': hashlib.sha256((HERE.parent / folder / 'results.json').read_bytes()).hexdigest()}
status = subprocess.run(['git', '-C', str(WORKSPACE / 'pipocket'), 'status', '--short', '--untracked-files=no'],
                        check=True, capture_output=True, text=True).stdout
assert not status, status
audit = {'kind': 'static source audit; no new runtime or UI tests',
         'zip_sha256': hashlib.sha256(ZIP.read_bytes()).hexdigest(),
         'dart_files_equal_zip': len(names), 'source_sha256': source_hashes,
         'reviewed_callchain_ranges': RANGES, 'historical_results_verified_not_rerun': historical,
         'production_tracked_status': status}
(HERE / 'audit.json').write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding='utf-8')
print(f'ZIP/workspace match: {len(names)} Dart sources; selected callchain excerpts: {len(RANGES)} files.')
print('Production tracked status: clean. Prior runtime results verified, not rerun.')
