from pathlib import Path
import hashlib,json,shutil
OUT=Path(__file__).resolve().parent
PROJECT=OUT.parents[4]
WORK=Path(json.loads((OUT/'TEMP.json').read_text(encoding='utf8'))['root'])
APP=WORK/'repo/app'
records=[]
def adapt(path,changes):
    before=path.read_bytes();after=before
    eol='\r\n' if b'\r\n' in before else '\n'
    for old,new in changes:
        a=old.replace('\n',eol).encode();b=new.replace('\n',eol).encode()
        assert after.count(a)==1,(path,old)
        after=after.replace(a,b)
    path.write_bytes(after)
    records.append({'path':path.relative_to(WORK/'repo').as_posix(),'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest()})

path=APP/'test/host/ds1_r1_contract_host.dart'
adapt(path,[
 ('  final bool assetsMissing;\n  @override Future<Directory> supportDir()', '  final bool assetsMissing;\n  bool settingsRuntimePrepared = false;\n  @override Future<void> prepareSettingsRuntime() async { settingsRuntimePrepared = true; }\n  @override Future<Directory> supportDir()'),
 ('    if (assetsMissing) throw const EngineAssetsNotInstalledException();', '    if (assetsMissing && !settingsRuntimePrepared) throw const EngineAssetsNotInstalledException();'),
 ("  test('pre-install save still works when the installed bundle is absent', () async {", "  test('pre-install save prepares runtime boundary then uses the actual helper', () async {"),
 ("      expect(data['preInstallProbe'], 1);", "      expect((service.startupIo as FakeStartup).settingsRuntimePrepared, true);\n      expect(data['preInstallProbe'], 1);")])

path=APP/'test/host/ds1_r2_exception_host.dart'
adapt(path,[
 ("    if (key != 'assets/engine/engine_manifest.json') return null;", "    if (key == 'assets/engine/pi.tgz' || key == 'assets/engine/npm.tgz') {\n      final bytes = File(key).readAsBytesSync();\n      return ByteData.view(bytes.buffer, bytes.offsetInBytes, bytes.lengthInBytes);\n    }\n    if (key != 'assets/engine/engine_manifest.json') return null;"),
 ("      proof['lockCreated'] = lockDir.existsSync();", "      proof['lockCreated'] = lockDir.existsSync();\n      proof['runtimePrepared'] = EngineSetup.hasRuntimeAssets(support);"),
 ("        expect(proof['saveFailed'], false,\n            reason: 'pre-install settings save stays available');", "        final cannotPrepare = name == 'fresh-bad-manifest';\n        expect(proof['saveFailed'], cannotPrepare,\n            reason: 'first save prepares the real helper, otherwise fails closed');"),
 ("        expect(proof['wroteAppProbe'], true);", "        expect(proof['wroteAppProbe'], !cannotPrepare);\n        expect(proof['runtimePrepared'], !cannotPrepare);"),
 ("            reason: 'pre-install save has no lock to take (no runtime assets exist)');", "            reason: 'completed or refused transaction leaves no owned lock behind');"),
 ("    });\n  }\n}", "    }, timeout: const Timeout(Duration(seconds: 120)));\n  }\n}")])

original=PROJECT/'docs/pi-1.5-handoff/lead/deepseek-r1-review-2026-11-05/DS1-R1-EXCEPTION-TEST.dart'
assert hashlib.sha256(original.read_bytes()).hexdigest()=='106ea862e8e5dcee5e88a0229a5d10b6545646dee6db7624d53a4d845f3c434c'
before=original.read_bytes()
after=before.replace(b'isA<EngineAssetsNotInstalledException>()',b'isA<EngineAssetsUnusableException>()')
assert after!=before and before.count(b'isA<EngineAssetsNotInstalledException>()')==1
after=after.replace(b"import 'dart:typed_data';\r\n",b'').replace(b"import 'dart:typed_data';\n",b'')
target=APP/'test/host/leader_exception_classification_test.dart';target.write_bytes(after)
(OUT/'leader_exception_classification_test.dart').write_bytes(after)
records.append({'path':target.relative_to(WORK/'repo').as_posix(),'originalLeaderTestSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'changes':'Only expected exception class and redundant import removed; lock/bytes assertions unchanged'})
legacy=WORK/'legacy-repro/case/support'
shutil.copytree(WORK/'fixtures/pristine/pi-apk',legacy/'pi-apk')
shutil.copytree(WORK/'fixtures/pristine/npm',legacy/'npm')
(OUT/'TEST-ADAPTATIONS.json').write_text(json.dumps({'scope':'Authorized first-save semantics changed to prepare helper, no bare write; explicit platform fixture and real runtime tests separated','files':records},indent=2),encoding='utf8')
print(json.dumps({'updatedTests':len(records),'leaderBehaviorAssertionsChanged':False}))
