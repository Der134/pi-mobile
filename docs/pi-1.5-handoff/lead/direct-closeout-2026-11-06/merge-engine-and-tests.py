from pathlib import Path
import hashlib
import json
import subprocess

out = Path(__file__).resolve().parent
meta = json.loads((out / 'TEMP.json').read_text())
repo, work = Path(meta['repo']), Path(meta['root'])
commands = []
for name, cwd in [('engine-settings-first-create.patch', work / 'engine'), ('engine-auth-first-create.patch', work / 'engine'), ('tests-existing-contract-adaptation.patch', repo), ('tests-engine-first-create.patch', repo)]:
    patch = out / 'DS1' / name
    for option in [['--check'], []]:
        argv = ['git', '-c', 'core.autocrlf=false', 'apply', *option, str(patch)]
        result = subprocess.run(argv, cwd=cwd, capture_output=True)
        commands.append({'argv': argv, 'cwd': str(cwd), 'exit': result.returncode, 'stderr': result.stderr.decode('utf8', errors='replace'), 'patchSha256': hashlib.sha256(patch.read_bytes()).hexdigest()})
        assert result.returncode == 0, result.stderr
records = []
for name in ['provider_form_lifecycle_test.dart', 'model_picker_lifecycle_test.dart']:
    path = repo / 'app/test/runtime' / name
    before = path.read_bytes(); eol = '\r\n' if b'\r\n' in before else '\n'
    text = before.decode('utf8')
    if "import 'settings_override.dart';" not in text:
        anchor = "import 'dart:io';"
        text = text.replace(anchor, anchor + eol + "import 'settings_override.dart';", 1)
    if "import 'package:pipocket/engine_service.dart';" not in text:
        anchor = "import 'dart:io';"
        text = text.replace(anchor, anchor + eol + "import 'package:pipocket/engine_service.dart';", 1)
    anchor = '    final root = Directory('
    assert text.count(anchor) == 1, name
    insert = ("    final priorTransaction = EngineService.debugSettingsTransactionOverride;" + eol +
        "    EngineService.debugSettingsTransactionOverride = skipSettingsTransaction;" + eol +
        "    addTearDown(() => EngineService.debugSettingsTransactionOverride = priorTransaction);" + eol)
    text = text.replace(anchor, insert + anchor, 1)
    after = text.encode('utf8'); path.write_bytes(after)
    records.append({'path': path.relative_to(repo).as_posix(), 'beforeSha256': hashlib.sha256(before).hexdigest(), 'afterSha256': hashlib.sha256(after).hexdigest(), 'boundary': 'UI lifecycle tests own config files; real helper/lock tested independently; production override remains null'})
(out / 'ENGINE-AND-TEST-MERGE.json').write_text(json.dumps({'commands': commands, 'testPlatformUpdates': records}, indent=2), encoding='utf8')
print(json.dumps({'checkApplySteps': len(commands), 'explicitUITestBoundaries': len(records)}))
