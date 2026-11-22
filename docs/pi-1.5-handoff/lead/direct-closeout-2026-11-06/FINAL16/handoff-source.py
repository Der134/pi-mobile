from pathlib import Path
import difflib
import hashlib
import json
import subprocess
import zipfile

out=Path(__file__).resolve().parent
root=out.parent
project=root.parents[3]
work=Path(json.loads((root/'TEMP.json').read_text())['root'])
candidate=out/'candidate-source.zip'
baseline=project/'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(candidate.read_bytes())=='7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659'
assert sha(baseline.read_bytes())=='9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
changes=[]
with zipfile.ZipFile(baseline) as old,zipfile.ZipFile(candidate) as new:
    a=set(old.namelist());b=set(new.namelist())
    omitted=a-b
    assert omitted=={'app/android/local.properties','ondevice-android/template-compose/local.properties','ondevice-android/template-gradle/local.properties'},omitted
    for name in sorted(b):
        before=old.read(name) if name in a else None
        after=new.read(name)
        if before!=after:
            changes.append({'path':name,'beforeSha256':sha(before) if before is not None else None,'afterSha256':sha(after),'beforeBytes':len(before) if before is not None else None,'afterBytes':len(after)})
    for name in sorted(omitted):
        changes.append({'path':name,'beforeSha256':sha(old.read(name)),'afterSha256':None,'change':'Machine-local SDK properties excluded by build isolation policy; regenerate for the local SDK, no product source omitted'})
    for kind,predicate in [('product-code',lambda n:n.startswith('app/lib/')),('tests',lambda n:n.startswith('app/test/'))]:
        patch=[];selected=[]
        for e in changes:
            n=e['path']
            if not predicate(n):continue
            before=old.read(n) if n in a else b''
            after=new.read(n)
            assert (not before or before.endswith(b'\n')) and after.endswith(b'\n'),n
            patch.extend(difflib.unified_diff(before.decode('utf8').splitlines(keepends=True),after.decode('utf8').splitlines(keepends=True),fromfile='a/'+n if before else '/dev/null',tofile='b/'+n,lineterm='\n'))
            selected.append(e)
        target=out/(kind+'-vs-C3.patch')
        target.write_bytes(''.join(patch).encode('utf8'))
        check=work/('handoff-'+kind+'-check')
        check.mkdir()
        for e in selected:
            if e['beforeSha256']:
                p=check/e['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old.read(e['path']))
        commands=[]
        for dry in [True,False]:
            argv=['git','-c','core.autocrlf=false','apply',*(['--check'] if dry else []),str(target)]
            p=subprocess.run(argv,cwd=check,capture_output=True)
            commands.append({'argv':argv,'exit':p.returncode,'stderr':p.stderr.decode(errors='replace')})
            assert p.returncode==0,p.stderr
        for e in selected:assert sha((check/e['path']).read_bytes())==e['afterSha256'],e['path']
        (out/(kind+'-PATCH-CHECK.json')).write_text(json.dumps({'patchSha256':sha(target.read_bytes()),'files':len(selected),'commands':commands,'allAfterImagesMatch':True,'scope':'Optional cumulative patch against original C3 only. Candidate source already contains these changes; never reapply to asset16 source.'},indent=2),encoding='utf8')
(out/'CHANGED_FILES.json').write_text(json.dumps({'baselineArchiveSha256':sha(baseline.read_bytes()),'candidateArchiveSha256':sha(candidate.read_bytes()),'changes':changes,'sourceFiles':len(b),'scope':'Full cumulative difference from original C3 source; assets supplied as exact archive members, code and tests separate reviewed text patches'},indent=2),encoding='utf8')
print(json.dumps({'changedFiles':len(changes),'sourceFiles':len(b)}))
