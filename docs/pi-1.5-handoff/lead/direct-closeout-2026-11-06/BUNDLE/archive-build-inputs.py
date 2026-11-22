from pathlib import Path
import hashlib
import json
import shutil

out=Path(__file__).resolve().parent
build=json.loads((out/'BUILD.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for item in build['overlayModules']:
    source=Path(item['source'])
    assert sha(source)==item['afterSha256']
    target=out/'input-modules'/item['path']
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source,target)
    assert sha(target)==item['afterSha256']
root_meta=json.loads((out.parent/'TEMP.json').read_text())
source=Path(root_meta['repo'])/'app/lib/settings_file_lock.dart'
raw=source.read_bytes()
program=raw.decode('utf8').split('const String settingsLockProgram = r"""',1)[1].split('""";',1)[0]
target=out/'actual-app-settings-helper.cjs'
target.write_text(program,encoding='utf8',newline='')
(out/'APP-HELPER-SOURCE.json').write_text(json.dumps({'source':str(source),'sourceSha256':hashlib.sha256(raw).hexdigest(),'extractedProgramSha256':sha(target),'scope':'Exact extraction of actual App settingsLockProgram; not a reimplementation'},indent=2),encoding='utf8')
