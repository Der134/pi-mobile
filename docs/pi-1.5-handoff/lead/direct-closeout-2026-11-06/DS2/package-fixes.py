from pathlib import Path
import ast, datetime, difflib, hashlib, json, shutil, subprocess
out=Path(__file__).resolve().parent
project=out.parents[4]
source=project/'docs/pi-1.5-handoff/deepseek-workers/DS2-R2'
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
candidate=work/'candidate'
paths=['ds6/APP-WORKFLOW.md','ds6/ds6_app_runner.py','ds6/ds6_common.py','ds6/ds6_events.py','ds6/fixture/matrix-faux.ts','ds6/fixture/fresh-faux.ts','tests/support/app_e2e.py','tests/test_safety_closeout.py']
check=work/'final-patch-check';check.mkdir()
patch_lines=[];rows=[]
for rel in paths:
    old=(source/rel).read_bytes() if (source/rel).is_file() else b''
    new=(candidate/rel).read_bytes();assert new!=old,rel
    p=out/'files'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(new)
    if (source/rel).is_file():
        p=check/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old)
    for line in difflib.unified_diff(old.decode('utf8').splitlines(True),new.decode('utf8').splitlines(True),fromfile='a/'+rel,tofile='b/'+rel):
        patch_lines.append(line if line.endswith('\n') else line+'\n\\ No newline at end of file\n')
    rows.append({'path':rel,'beforeSha256':hashlib.sha256(old).hexdigest() if old else None,'afterSha256':hashlib.sha256(new).hexdigest(),'beforeBytes':len(old),'afterBytes':len(new),'CRLFBefore':old.count(b'\r\n'),'CRLFAfter':new.count(b'\r\n')})
    if rel.endswith('.py'):ast.parse(new,filename=rel)
patch=out/'patches/ds2-direct-vs-r2.patch';patch.parent.mkdir(exist_ok=True);patch.write_bytes(''.join(patch_lines).encode('utf8'))
commands=[]
for opts in [['--check'],[]]:
    argv=['git','-c','core.autocrlf=false','apply',*opts,str(patch)]
    r=subprocess.run(argv,cwd=check,capture_output=True)
    commands.append({'argv':argv,'cwd':str(check),'exit':r.returncode,'stderr':r.stderr.decode('utf8',errors='replace')});assert r.returncode==0,r.stderr
for rel in paths:assert (check/rel).read_bytes()==(candidate/rel).read_bytes(),rel
(out/'PATCH-VERIFICATION.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'base':'Sealed DS2-R2, no product change','sourceManifestSha256':hashlib.sha256((source/'SHA256.json').read_bytes()).hexdigest(),'patchSha256':hashlib.sha256(patch.read_bytes()).hexdigest(),'postImages':rows,'commands':commands,'allPostImagesByteEqual':True,'pythonAstErrors':0},ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'changedFiles':len(rows),'patchSha256':hashlib.sha256(patch.read_bytes()).hexdigest(),'checkApplyAndPostImages':True}))
