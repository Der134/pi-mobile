from pathlib import Path
import difflib,hashlib,json,shutil,subprocess,sys

out=Path(__file__).resolve().parent
info=json.loads((out/'variant-inputs.json').read_text(encoding='utf8'))
baseline,variant=Path(info['baseline']),Path(info['variant'])
linear=len(sys.argv)>1 and sys.argv[1]=='proposal'
if linear:variant=variant.parent/'variant-linear-proposal'
files=['app/lib/engine_log.dart','app/lib/engine_service.dart']
parts=[];rows=[]
for name in files:
    old=(baseline/name).read_bytes();new=(variant/name).read_bytes()
    parts.extend(difflib.unified_diff(old.decode('utf8').splitlines(keepends=True),new.decode('utf8').splitlines(keepends=True),fromfile='a/'+name,tofile='b/'+name))
    target=out/('variant-linear-files' if linear else 'variant-files')/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(new)
    rows.append({'path':name,'beforeSha256':hashlib.sha256(old).hexdigest(),'afterSha256':hashlib.sha256(new).hexdigest(),'beforeCrlf':old.count(b'\r\n'),'afterCrlf':new.count(b'\r\n')})
patch=out/('diagnostic-leaf-fix-v2.patch' if linear else 'diagnostic-leaf-fix.patch')
patch.write_bytes(''.join(parts).encode('utf8'))
check=variant.parent/('patch-check-linear' if linear else 'patch-check')
shutil.copytree(baseline/'app/lib',check/'app/lib')
commands=[]
for args in [['git','-c','core.autocrlf=false','apply','--check',str(patch)],['git','-c','core.autocrlf=false','apply',str(patch)]]:
    p=subprocess.run(args,cwd=check,capture_output=True)
    commands.append({'args':args,'exit':p.returncode})
    assert p.returncode==0,p.stderr
assert all((check/name).read_bytes()==(variant/name).read_bytes() for name in files)
for name,args in [('engine-log-analyze',['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','analyze','app/lib/engine_log.dart']),('probe-analyze',['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','analyze','probe.dart'])]:
    p=subprocess.run(args,cwd=variant,capture_output=True,timeout=60)
    prefix='linear-' if linear else ''
    (out/(prefix+name+'.stdout')).write_bytes(p.stdout);(out/(prefix+name+'.stderr')).write_bytes(p.stderr)
    commands.append({'args':args,'exit':p.returncode})
    assert p.returncode==0,p.stdout.decode('utf8')+p.stderr.decode('utf8')
result={'scope':'diagnostic candidate only; baseline is published trace-structured source, not normal v2 source','files':rows,'patchSha256':hashlib.sha256(patch.read_bytes()).hexdigest(),'patchCheckAndApplyByteExact':True,'commands':commands,'apkBuilt':False,'deviceTested':False}
(out/('variant-linear-delivery.json' if linear else 'variant-delivery.json')).write_text(json.dumps(result,indent=2),encoding='utf8')
print(json.dumps(result))
