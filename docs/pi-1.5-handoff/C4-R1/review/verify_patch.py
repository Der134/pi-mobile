from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import tempfile

OUT=Path(__file__).resolve().parent
MAIN=OUT.parent/'main-task'
owned=Path(tempfile.mkdtemp(prefix='pipocket-c4-review-patch-')).resolve()
target=owned/'npm/node_modules/pi-powerline-footer/index.ts'
target.parent.mkdir(parents=True)
before=(MAIN/'powerline-index.before.ts').read_bytes()
after=(MAIN/'powerline-index.ts').read_bytes()
target.write_bytes(before)
sha=lambda raw:hashlib.sha256(raw).hexdigest()
commands=[]
try:
    for extra in [['--check'],[]]:
        argv=['git','-c','core.autocrlf=false','apply',*extra,str((MAIN/'powerline-rpc.patch').resolve())]
        proc=subprocess.run(argv,cwd=owned,capture_output=True,text=True,encoding='utf8')
        commands.append({'argv':argv,'cwd':str(owned),'exit':proc.returncode,'stdout':proc.stdout,'stderr':proc.stderr})
        assert proc.returncode==0,commands[-1]
    actual=target.read_bytes()
    assert actual==after
    result={'classification':'FACT','beforeSha256':sha(before),'patchSha256':sha((MAIN/'powerline-rpc.patch').read_bytes()),
            'expectedAfterSha256':sha(after),'actualAfterSha256':sha(actual),'exactBytesEqual':actual==after,'commands':commands}
finally:
    assert owned.parent==Path(tempfile.gettempdir()).resolve() and owned.name.startswith('pipocket-c4-review-patch-')
    shutil.rmtree(owned)
result['tempDeleted']=not owned.exists()
(OUT/'PATCH-VERIFY.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'exactBytesEqual':result['exactBytesEqual'],'actualAfterSha256':result['actualAfterSha256'],'tempDeleted':result['tempDeleted']}))
