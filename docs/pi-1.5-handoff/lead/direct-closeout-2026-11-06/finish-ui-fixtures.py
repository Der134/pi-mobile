from pathlib import Path
import hashlib
import json

out = Path(__file__).resolve().parent
repo = Path(json.loads((out / 'TEMP.json').read_text())['repo'])
verified = []
for name, base in [('ENGINE-FIRST-CREATE-PATCH.json', Path(json.loads((out / 'TEMP.json').read_text())['root']) / 'engine'), ('ENGINE-AUTH-FIRST-CREATE-PATCH.json', Path(json.loads((out / 'TEMP.json').read_text())['root']) / 'engine')]:
    row = json.loads((out / 'DS1' / name).read_text())
    assert hashlib.sha256((base / row['path']).read_bytes()).hexdigest() == row['afterSha256']
    verified.append({'path': row['path'], 'sha256': row['afterSha256']})
for name in ['TEST-PATCH-VERIFICATION.json', 'ENGINE-TEST-PATCH.json']:
    data = json.loads((out / 'DS1' / name).read_text())
    for row in data['files']:
        assert hashlib.sha256((repo / row['path']).read_bytes()).hexdigest() == row['afterSha256']
        verified.append({'path': row['path'], 'sha256': row['afterSha256']})
records = []
for name in ['provider_form_lifecycle_test.dart', 'model_picker_lifecycle_test.dart']:
    path = repo / 'app/test/runtime' / name
    before = path.read_bytes(); eol = '\r\n' if b'\r\n' in before else '\n'
    text = before.decode('utf8')
    imports = ["import 'settings_override.dart';", "import 'package:pipocket/engine_service.dart';"]
    for entry in imports:
        if entry not in text:
            text = text.replace("import 'dart:io';", "import 'dart:io';" + eol + entry, 1)
    if name.startswith('provider'):
        anchor = '  setUp(() {' + eol
        indentation = '    '
    else:
        anchor = "  testWidgets('actual chat model search selection survives sheet exit', (tester) async {" + eol
        indentation = '    '
    assert text.count(anchor) == 1
    addition = (indentation + "final priorTransaction = EngineService.debugSettingsTransactionOverride;" + eol +
        indentation + "EngineService.debugSettingsTransactionOverride = skipSettingsTransaction;" + eol +
        indentation + "addTearDown(() => EngineService.debugSettingsTransactionOverride = priorTransaction);" + eol)
    text = text.replace(anchor, anchor + addition, 1)
    after = text.encode('utf8'); path.write_bytes(after)
    records.append({'path': path.relative_to(repo).as_posix(), 'beforeSha256': hashlib.sha256(before).hexdigest(), 'afterSha256': hashlib.sha256(after).hexdigest(), 'boundary': 'UI-only fixture owns disk and overrides native transaction; actual lock tested separately'})
(out / 'ENGINE-AND-TEST-MERGE.json').write_text(json.dumps({'previousInvocation': 'merge-engine-and-tests.py successfully checked/applied four patches before UI fixture anchor failed; no rerun of mutation', 'allPatchPostImagesVerified': verified, 'testPlatformUpdates': records}, indent=2), encoding='utf8')
print(json.dumps({'verifiedPostImages': len(verified), 'explicitUITestBoundaries': len(records)}))
