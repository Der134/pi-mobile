from pathlib import Path
import difflib,hashlib,json
OUT=Path(__file__).resolve().parent
WORK=Path(json.loads((OUT/'TEMP.json').read_text())['root'])
APP=WORK/'repo/app'
records=[];patch=[]
for name,changes in [
    ('lens_startup_test.dart',[("import 'engine_lifecycle_test.dart' as helpers;","import 'engine_lifecycle_test.dart' as helpers;\nimport 'settings_override.dart';"),("service = EngineService(launcher: launcher,", "service = EngineService(settingsTransactionOverride: skipSettingsTransaction, launcher: launcher,")]),
    ('model_picker_lifecycle_test.dart',[("EngineService.debugSettingsTransactionOverride = skipSettingsTransaction;","EngineService.debugSettingsTransactionOverride = passthroughSettingsTransaction;")])]:
    p=APP/'test/runtime'/name;before=p.read_bytes();eol='\r\n' if b'\r\n' in before else '\n';after=before
    for old,new in changes:
        old=old.replace('\n',eol).encode();new=new.replace('\n',eol).encode()
        assert after.count(old)==1,(name,old)
        after=after.replace(old,new)
    p.write_bytes(after)
    relative=p.relative_to(WORK/'repo').as_posix()
    patch.extend(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile='a/'+relative,tofile='b/'+relative))
    records.append({'path':relative,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'change':'Test environment only: explicit existing transaction boundary substitute; assertions unchanged'})
(OUT/'RUNTIME-FIXTURE-ADAPTATIONS.json').write_text(json.dumps(records,indent=2),encoding='utf8')
(OUT/'runtime-fixture-adaptations.patch').write_bytes(''.join(patch).encode())
print(json.dumps({'files':len(records),'expectedAssertionsChanged':False}))
