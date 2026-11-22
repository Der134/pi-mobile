from pathlib import Path
import datetime,hashlib,json,subprocess

out=Path(__file__).resolve().parent/'phone'
cfg=json.loads((out/'fixture.json').read_text(encoding='utf8'))
adb='D:/Android/sdk/platform-tools/adb.exe';serial='3B1647011PA00000';pkg='com.pipocket.pipoc.debug'
def run(label,args):
    cmd=[adb,'-s',serial,*map(str,args)]
    p=subprocess.run(cmd,capture_output=True,timeout=60)
    with (out/'commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'name':label,'argv':cmd,'exit':p.returncode})+'\n')
    if p.returncode:raise RuntimeError(label+': '+p.stderr.decode(errors='replace'))
    return p.stdout
prior=run('reverse-before',['reverse','--list']).decode()
if 'tcp:18876' in prior:raise RuntimeError('reverse already in use')
run('reverse-add',['reverse','tcp:18876','tcp:18876'])
run('extension-dir',['shell','run-as',pkg,'mkdir','-p','files/pihome/extensions'])
checks=[]
for source,target in [(cfg['probe'],'files/pihome/extensions/probe-direct-c3.ts'),(cfg['image'],'files/probe-c1-r2-image.png')]:
    source=Path(source);transfer='/data/local/tmp/probe-direct-c3-'+source.name
    run('fixture-push',['push',source,transfer])
    run('fixture-copy',['shell','run-as',pkg,'cp',transfer,target])
    actual=run('fixture-readback',['exec-out','run-as',pkg,'cat',target])
    expected=hashlib.sha256(source.read_bytes()).hexdigest()
    assert hashlib.sha256(actual).hexdigest()==expected
    run('fixture-transfer-clean',['shell','rm','-f',transfer])
    checks.append({'target':target,'sha256':expected})
(out/'staged.json').write_text(json.dumps(checks,indent=2),encoding='utf8')
print(json.dumps({'staged':len(checks),'reverse':'18876'}))
