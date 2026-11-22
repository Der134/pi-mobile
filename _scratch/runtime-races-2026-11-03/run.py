"""Isolated review harness. No production writes, ADB, network or model calls."""
import hashlib
import json
import pathlib
import subprocess
import tempfile
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
ZIP = pathlib.Path('C:/Users/12648/Desktop/PiPocket-Review-Packs/PiPocket-Review-2-Code.zip')
DART = pathlib.Path('F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe')
CORE = ['engine_service.dart', 'session_manager.dart', 'workspace_manager.dart',
        'workspace_paths.dart', 'session_files.dart', 'engine_log.dart',
        'context_stats.dart', 'extension_ui.dart', 'restart_policy.dart']

def run():
    results = []
    with tempfile.TemporaryDirectory(prefix='pipocket-race-review-') as tmp:
        root = pathlib.Path(tmp)
        lib = root / 'lib'
        lib.mkdir()
        manifest = {'zip_sha256': hashlib.sha256(ZIP.read_bytes()).hexdigest(), 'files': {}}
        with zipfile.ZipFile(ZIP) as z:
            for name in CORE:
                data = z.read('app/lib/' + name)
                original = data.decode('utf-8-sig')
                effective = original
                if name == 'engine_service.dart':
                    effective = original.replace("import 'dart:io';", "import 'dart:io' hide Process;\nimport '../process_adapter.dart';")
                    assert effective.replace("import 'dart:io' hide Process;\nimport '../process_adapter.dart';", "import 'dart:io';") == original
                (lib / name).write_bytes(effective.encode('utf-8') if name == 'engine_service.dart' else data)
                manifest['files'][name] = {'zip_sha256': hashlib.sha256(data).hexdigest(),
                    'test_sha256': hashlib.sha256((lib / name).read_bytes()).hexdigest(),
                    'change': 'Process import redirection only' if name == 'engine_service.dart' else 'none (exact byte copy)'}
        for name in ['harness.dart', 'process_adapter.dart', 'child.dart']:
            (root / name).write_bytes((HERE / name).read_bytes())
        for name in ['engine_setup.dart', 'notification_permission.dart']:
            (lib / name).write_bytes((HERE / 'stubs' / name).read_bytes())
        packages = []
        for pkg, files in {'flutter': ['foundation.dart', 'services.dart'],
                           'shared_preferences': ['shared_preferences.dart']}.items():
            dest = root / pkg / 'lib'
            dest.mkdir(parents=True)
            for name in files:
                (dest / name).write_bytes((HERE / 'stubs' / name).read_bytes())
            packages.append({'name': pkg, 'rootUri': (root / pkg).as_uri() + '/',
                             'packageUri': 'lib/', 'languageVersion': '3.0'})
        config = root / 'packages.json'
        config.write_text(json.dumps({'configVersion': 2, 'packages': packages}), encoding='utf-8')
        (HERE / 'source-manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
        cases = ['serial_control', 'stop_during_start', 'old_exit_after_restart',
                 'session_serial', 'session_interleave',
                 'framing_control', 'tail_normal', 'tail_before_listener', 'tail_newline_before_listener']
        for case in cases:
            for repeat in range(1, 6):
                proc = subprocess.run([str(DART), '--packages=' + str(config),
                    str(root / 'harness.dart'), case], cwd=root,
                    capture_output=True, encoding='utf-8', errors='replace', timeout=20)
                result = {'case': case, 'repeat': repeat, 'exit': proc.returncode,
                          'stdout': proc.stdout, 'stderr': proc.stderr}
                results.append(result)
                print(case, repeat, 'exit=' + str(proc.returncode), flush=True)
                if proc.returncode:
                    print(proc.stdout, proc.stderr, flush=True)
                    break
        (HERE / 'results.json').write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding='utf-8')
    print('Temporary environment removed.', flush=True)
    if len(results) != len(cases) * 5 or any(r['exit'] != 0 for r in results):
        raise SystemExit('Review test failures; see results.json')

if __name__ == '__main__':
    run()
