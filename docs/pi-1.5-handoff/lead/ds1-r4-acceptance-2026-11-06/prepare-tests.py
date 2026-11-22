from pathlib import Path
import hashlib,json,os,shutil,subprocess,uuid,zipfile
out=Path(__file__).parent
if (out/'WORKSPACE.json').exists():
    root=Path(json.loads((out/'WORKSPACE.json').read_text())['root'])
    root.resolve().relative_to(Path(os.environ['PI_ANDROID_WORKSPACE_ROOT']).resolve())
    if (root/'owner.txt').read_text(encoding='utf8')!=str(out):raise ValueError('Owner mismatch')
else:
    root=Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])/('lead-ds1r4-'+uuid.uuid4().hex[:10])
    root.mkdir();(root/'owner.txt').write_text(str(out),encoding='utf8')
(out/'WORKSPACE.json').write_text(json.dumps({'root':str(root),'owner':str(out)},indent=2)+'\n',encoding='utf8')
src=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4')
entry='F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd'
records=[]
def run(args,cwd=root):
    r=subprocess.run(['cmd.exe','/d','/c',entry,*map(str,args)],cwd=cwd,capture_output=True,text=True,encoding='utf8')
    records.append({'argv':list(map(str,args)),'cwd':str(cwd),'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
    if r.returncode:raise ValueError(r.stderr)
for row in json.loads((out/'FIXES.json').read_text()):
    rel=row['target'];p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src/rel,p)
    patch=out/('fix-'+p.stem+'.patch')
    run(['git','-c','core.autocrlf=false','apply','--check',patch]);run(['git','-c','core.autocrlf=false','apply',patch])
    if hashlib.sha256(p.read_bytes()).hexdigest()!=row['afterSha256']:raise ValueError('Afterimage mismatch')
shutil.copyfile(out/'files/scripts/Get-DS1ResidualCandidates.ps1',root/'scripts/Get-DS1ResidualCandidates.ps1')
shutil.copyfile(root/'entry/Run-IsolatedHostCase.ps1',root/'entry/Run-IsolatedHostCase-R4.ps1')
archive=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
with archive.open('rb') as s:digest=hashlib.file_digest(s,'sha256').hexdigest()
if digest!='7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659':raise ValueError('Source changed')
with zipfile.ZipFile(archive) as z:
    count=0
    for name in z.namelist():
        rel=Path(name)
        if name.startswith('app/lib/') and not name.endswith('/') or name=='app/test/host/leader_settings_closeout_test.dart':
            p=root/'repo'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(name));count+=1
if count!=75:raise ValueError('Minimal skeleton count changed')
shutil.copyfile(src/'scripts/prep-fixtures-r4.ps1',root/'scripts/prep-fixtures-r4.ps1')
(root/'checks').mkdir(exist_ok=True)
run(['pwsh','-NoProfile','-File',root/'scripts/prep-fixtures-r4.ps1','-Root',root])
(out/'PREPARE-CHECKS.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf8')
print(json.dumps({'root':str(root),'patchChecks':len(records),'minimalSourceMembers':count}))
