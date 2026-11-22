import argparse, hashlib, json, subprocess, tarfile, tempfile, time, zipfile
from pathlib import Path

OUT=Path(__file__).resolve().parent
LOG=OUT/'tablet'
ADB=['D:/Android/sdk/platform-tools/adb.exe','-s','02888C1205441540']
PKG='com.pipocket.pipoc.debug'
def call(name,args):
    result=subprocess.run([*ADB,*args],capture_output=True,timeout=120)
    (LOG/(name+'.stdout')).write_bytes(result.stdout)
    (LOG/(name+'.stderr')).write_bytes(result.stderr)
    with (LOG/'commands.jsonl').open('a',encoding='utf-8') as file:file.write(json.dumps({'at':time.time(),'name':name,'argv':[*ADB,*args],'cwd':str(Path.cwd()),'exit':result.returncode})+'\n')
    if result.returncode:raise RuntimeError(name+': '+result.stderr.decode('utf-8','replace'))
    return result.stdout
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def owned():
    path=Path(json.loads((OUT/'TEMP-OWNERSHIP.json').read_text(encoding='utf-8'))['path']).resolve()
    assert path.parent==Path(tempfile.gettempdir()).resolve() and path.name.startswith('pipocket-C4-R2-device-')
    return path
def stage(source,target,label):
    assert target.startswith('files/') and '..' not in target.split('/')
    remote='/data/local/tmp/probe-C4-R2-'+Path(source).name
    call(label+'-push',['push',str(source),remote])
    call(label+'-copy',['shell','run-as',PKG,'cp',remote,target])
    call(label+'-remove-stage',['shell','rm','-f',remote])
    actual=call(label+'-read',['exec-out','run-as',PKG,'cat',target])
    assert hashlib.sha256(actual).hexdigest()==sha(Path(source))
    return hashlib.sha256(actual).hexdigest()

parser=argparse.ArgumentParser()
parser.add_argument('action',choices=['bind','seed','pull-models','pull-queue','pull-engine-args'])
parser.add_argument('--label',default='files')
args=parser.parse_args()
if args.action=='bind':
    assert not (OUT/'TEMP-OWNERSHIP.json').exists()
    root=Path(tempfile.mkdtemp(prefix='pipocket-C4-R2-device-'))
    (OUT/'TEMP-OWNERSHIP.json').write_text(json.dumps({'path':str(root),'owner':'C4-R2','created':time.time()},indent=2),encoding='utf-8')
    path=call('debug-pm-path',['shell','pm','path',PKG]).decode().strip().removeprefix('package:')
    assert path.startswith('/data/app/') and path.endswith('/base.apk')
    apk=root/'base.apk'
    call('debug-apk-pull',['pull',path,str(apk)])
    expected=json.loads((OUT.parent/'C3-R4/final-v2/apk-binding.json').read_text(encoding='utf-8'))['sha256']
    assert sha(apk)==expected
    with zipfile.ZipFile(apk) as archive:
        assert archive.testzip() is None
        manifest=json.loads(archive.read('assets/flutter_assets/assets/engine/engine_manifest.json'))
        pi_sha=hashlib.sha256(archive.read('assets/flutter_assets/assets/engine/pi.tgz')).hexdigest()
    assert manifest=={'assetVersion':13,'piVersion':'1.5.0'}
    (LOG/'INSTALLED-APK.json').write_text(json.dumps({'deviceBasePath':path,'devicePulledSha256':sha(apk),'candidateSha256':expected,
        'zipValid':True,'engineManifest':manifest,'piTgzSha256':pi_sha},indent=2),encoding='utf-8')
    print('BOUND',expected,manifest)
elif args.action=='seed':
    root=owned()
    call('seed-stop-debug',['shell','am','force-stop',PKG])
    call('seed-mkdir',['shell','run-as',PKG,'mkdir','-p','files/pihome'])
    package=OUT/'package-prep/probe-C4-powerline-debug.tar'
    assert sha(package)=='915464d898a0e0f1129978c8debcd973e0db2e7cd065d3e5c7dc88978f3197af'
    remote='/data/local/tmp/probe-C4-R2-powerline.tar'
    call('fixture-push',['push',str(package),remote])
    call('fixture-unpack',['shell','run-as',PKG,'tar','-xf',remote,'-C','files'])
    call('fixture-remove-stage',['shell','rm','-f',remote])
    models=stage(OUT/'consumer-prep/models.seed.json','files/pihome/models.json','seed-models')
    auth=stage(OUT/'consumer-prep/auth.seed.json','files/pihome/auth.json','seed-synthetic-auth')
    settings=call('seed-settings-read',['exec-out','run-as',PKG,'cat','files/pihome/settings.json'])
    (LOG/'settings-seed.actual.json').write_bytes(settings)
    (LOG/'SEED.json').write_text(json.dumps({'modelsSha256':models,'syntheticAuthSha256':auth,'packageFixtureSha256':sha(package),
        'scope':'fresh C4-owned debug app only; never official application data'},indent=2),encoding='utf-8')
    call('seed-relaunch',['shell','am','start','-n',PKG+'/com.pipocket.pipocket.MainActivity'])
    print('SEEDED',models)
else:
    target='files/pihome/models.json' if args.action=='pull-models' else ('files/engine_args.json' if args.action=='pull-engine-args' else 'files/pihome/powerline-footer/inbox.jsonl')
    data=call(args.label,['exec-out','run-as',PKG,'cat',target])
    path=LOG/(args.label+'.actual.json' if args.action!='pull-queue' else args.label+'.actual.jsonl')
    path.write_bytes(data)
    print(str(path),hashlib.sha256(data).hexdigest())
