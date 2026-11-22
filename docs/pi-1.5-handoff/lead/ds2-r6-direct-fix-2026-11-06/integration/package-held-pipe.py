import difflib,hashlib,json,os,pathlib,subprocess,zipfile
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/integration')
work=pathlib.Path(json.loads((out/'WORK-ROOT.json').read_text())['root'])
app=work/'source/app'; r6=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R6')
archive=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
target=work/'held-patch-check';target.mkdir(exist_ok=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def make_patch(rows,dest):
    text=''
    for path,old,new in rows:
        text+=''.join(difflib.unified_diff(old.decode('utf8').splitlines(keepends=True),new.decode('utf8').splitlines(keepends=True),fromfile='a/'+path if old else '/dev/null',tofile='b/'+path))
    dest.write_bytes(text.encode('utf8'))
def check_apply(patch):
    results=[]
    for mode in [['--check'],[]]:
        args=['git','-c','core.autocrlf=false','apply',*mode,str(patch)]
        p=subprocess.run(args,cwd=target,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8',errors='replace')
        results.append({'args':args,'exit':p.returncode,'stdout':p.stdout})
        if p.returncode: raise ValueError(p.stdout)
    return results
product=[]; testing=[]
for name in ['engine_service.dart','engine_runtime_deps.dart']:
    path='app/lib/'+name; old=(r6/('patches/after-images/app__lib__'+name)).read_bytes();new=(app/'lib'/name).read_bytes()
    p=target/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old);product.append((path,old,new))
with zipfile.ZipFile(archive) as z:
    path='app/test/runtime/engine_lifecycle_test.dart';old=z.read(path);new=(app/'test/runtime/engine_lifecycle_test.dart').read_bytes()
    p=target/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old);testing.append((path,old,new))
path='app/test/runtime/held_pipe_stop_test.dart';testing.append((path,b'',(app/'test/runtime/held_pipe_stop_test.dart').read_bytes()))
pp=out/'held-pipe-product.patch';tp=out/'held-pipe-tests.patch';make_patch(product,pp);make_patch(testing,tp)
results={'product':check_apply(pp),'tests':check_apply(tp),'productPatchSha256':sha(pp.read_bytes()),'testsPatchSha256':sha(tp.read_bytes()),'files':{}}
for path,old,new in product+testing:
    actual=(target/path).read_bytes()
    if actual!=new:raise ValueError('post-image mismatch '+path)
    results['files'][path]={'before':sha(old) if old else None,'after':sha(new)}
(out/'HELD-PATCH-CHECK.json').write_text(json.dumps(results,indent=2),encoding='utf8')
print(json.dumps({'productPatchSha256':results['productPatchSha256'],'testsPatchSha256':results['testsPatchSha256'],'files':results['files']}))
