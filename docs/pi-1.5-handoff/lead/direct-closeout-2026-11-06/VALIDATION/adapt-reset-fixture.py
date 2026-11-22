from pathlib import Path
import hashlib,json,shutil
OUT=Path(__file__).resolve().parent
WORK=Path(json.loads((OUT/'TEMP.json').read_text())['root'])
p=WORK/'repo/app/test/runtime/lens_public_reset_test.dart'
before=p.read_bytes();eol='\r\n' if b'\r\n' in before else '\n'
text=before.decode()
old="import 'package:pipocket/engine_setup.dart';"
new=old+"\nimport 'package:pipocket/engine_service.dart';\nimport 'settings_override.dart';"
assert text.count(old)==1;text=text.replace(old,new.replace('\n',eol))
old="    final base = Directory.systemTemp.createTempSync('ds2r2-public-reset-');"
new="""    final priorTransaction = EngineService.debugSettingsTransactionOverride;
    EngineService.debugSettingsTransactionOverride = passthroughSettingsTransaction;
    addTearDown(() => EngineService.debugSettingsTransactionOverride = priorTransaction);
"""+old
assert text.count(old)==1;text=text.replace(old,new.replace('\n',eol))
p.write_bytes(text.encode())
for suffix in ['stdout.jsonl','stderr']:
    src=OUT/('reset.'+suffix)
    if src.exists():shutil.copyfile(src,OUT/('reset-initial-missing-native-fixture.'+suffix))
(OUT/'RESET-FIXTURE-ADAPTATION.json').write_text(json.dumps({'path':str(p),'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(p.read_bytes()).hexdigest(),'change':'Test-only controlled reset archive has stand-in pi CLI and no proper-lockfile. Match existing runtime/settings_override.dart process-boundary pattern with passthroughSettingsTransaction for home initialization. All reset/quarantine/canary/link assertions retained. Production source untouched.','initialFailure':'Missing libc++_shared.so in controlled mock asset map, before reset recovery path. Fixture failure, not a production conclusion.'},indent=2),encoding='utf8')
print('reset fixture adapted; expected assertions unchanged')
