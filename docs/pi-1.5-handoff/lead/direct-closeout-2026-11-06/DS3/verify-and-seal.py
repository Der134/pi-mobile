from pathlib import Path
import datetime,hashlib,json,subprocess,zipfile
out=Path(__file__).resolve().parent
project=out.parents[4]
work=Path(json.loads((out/'WORK.json').read_text())['root'])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
cleanup={'classification':'FACT','attempt':{'action':'Native inline PowerShell exact-owned-root path validation followed by Remove-Item -LiteralPath -Recurse -Force','processCreated':False,'deletionExecuted':False,'reason':'CreateProcess rejected: blocked by policy'},'path':str(work),'existsAfter':work.exists(),'alternateToolShellOrDelegatedRetry':False,'oldDeniedRootsTouched':False}
(out/'CLEANUP.json').write_text(json.dumps(cleanup,indent=2),encoding='utf8')
source=project/'docs/pi-1.5-handoff/deepseek-workers/DS3-R2';manifest=source/'SHA256.json'
rows=json.loads(manifest.read_text())['rows']
assert sha(manifest)=='8673964c46e348d71be9a79ffa4bd8bfbe7b60821ed1b8a5be5c2297d9d19fdd'
for repeat in range(2):
    for row in rows:
        p=source/row['path'];assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256']
assert {p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file() and p!=manifest}=={r['path'] for r in rows}
candidate=out/'candidate';inner=json.loads((candidate/'SHA256.json').read_text())['rows']
for repeat in range(2):
    for row in inner:
        p=candidate/row['path'];assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256']
archive=out/'candidate-script-source.zip'
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for member in z.namelist():assert z.read(member)==(candidate/member).read_bytes()
patch=json.loads((out/'PATCH-VERIFICATION.json').read_text())
for row in patch['changedFiles']:assert sha(candidate/row['path'])==row['afterSha256']
assert sha(archive)==patch['sourceZipSha256']
status=subprocess.run(['git','-C',str(project/'pipocket'),'status','--porcelain=v1','-uno'],capture_output=True)
assert status.returncode==0
(out/'app-status-after.txt').write_bytes(status.stdout)
assert status.stdout==(out/'app-status-before.txt').read_bytes()
(out/'FINAL-VERIFICATION.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'original104MembersDoubleReadUnchanged':True,'candidateMembers':len(inner),'candidateDoubleReadMatch':True,'zipMatchesCandidateEveryByte':True,'patchAfterImages':len(patch['changedFiles']),'sharedPipocketStatusUnchanged':True,'sourceZipSha256':sha(archive),'cleanup':'retained after policy rejection; no retry'},indent=2),encoding='utf8')
outer=out/'SHA256.json'
files=sorted((p for p in out.rglob('*') if p.is_file() and p!=outer),key=lambda p:p.relative_to(out).as_posix())
entries=[{'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in files]
outer.write_text(json.dumps({'selfIncluded':False,'rows':entries},ensure_ascii=False,indent=2),encoding='utf8')
for repeat in range(2):
    for row in entries:
        p=out/row['path'];assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256']
assert {p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file() and p!=outer}=={r['path'] for r in entries}
print(json.dumps({'outerMembers':len(entries),'doubleReadAllMatch':True,'outerManifestSha256':sha(outer),'sourceZipSha256':sha(archive),'cleanupRetained':work.exists()}))
