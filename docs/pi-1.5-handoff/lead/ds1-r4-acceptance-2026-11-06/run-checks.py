from pathlib import Path
import hashlib,json,os,re,shutil,subprocess,time,sys
out=Path(__file__).parent
root=Path(json.loads((out/'WORKSPACE.json').read_text())['root'])
entry='F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd'
logs=out/'logs';logs.mkdir(exist_ok=True)
records=json.loads((out/'RUN-CHECKS.json').read_text()) if (out/'RUN-CHECKS.json').exists() else []
def run(name,args,want=0):
    start=time.time()
    r=subprocess.run(['cmd.exe','/d','/c',entry,*map(str,args)],cwd=root,capture_output=True,text=True,encoding='utf8',timeout=600)
    logname=name if not (logs/(name+'.stdout.txt')).exists() else name+'-attempt'+str(len(records)+1)
    (logs/(logname+'.stdout.txt')).write_text(r.stdout,encoding='utf8')
    (logs/(logname+'.stderr.txt')).write_text(r.stderr,encoding='utf8')
    row={'name':name,'argv':list(map(str,args)),'cwd':str(root),'exit':r.returncode,'expectedExit':want,'seconds':round(time.time()-start,3),
         'stdout':'logs/'+logname+'.stdout.txt','stderr':'logs/'+logname+'.stderr.txt'}
    records.append(row)
    (out/'RUN-CHECKS.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf8')
    print(json.dumps(row),flush=True)
    if r.returncode!=want:raise ValueError('Unexpected exit '+name+': '+r.stderr[-1500:])
    return r
if '--remaining' not in sys.argv:
    run('small-fixes',['pwsh','-NoProfile','-File',out/'test-small-fixes.ps1','-Root',root])
    r=run('io-failure',['pwsh','-NoProfile','-File',out/'run-info-io-test.ps1','-Root',root],8)
    s=json.loads(r.stdout.lstrip('\ufeff'))
    assert s['exitCode']==8 and s['cleanupVerified'] is True and not s['job']['assigned']
    assert 'run-info could not be written' in s['reason'] and s['gates']['handshakePassed'] is False
    assert Path(s['machineLog']).stat().st_size==0
    (out/'IO-FAILURE-CHECK.json').write_text(json.dumps({'case':'Real entry process with injected Set-Content path collision (directory in place of file)',
     'summary':s,'businessMachineBytes':0,'scope':'Targeted run-info failure; not all filesystem/OS failure modes'},indent=2)+'\n',encoding='utf8')
    run('fault-gates',['pwsh','-NoProfile','-File',root/'scripts/run-gates-fault-r4.ps1','-Root',root])
run('kill-on-close',['pwsh','-NoProfile','-File',root/'scripts/run-kill-on-close-r4.ps1','-Root',root])
run('debug-flags',['pwsh','-NoProfile','-File',root/'scripts/debug-flags.ps1','-Entry',root/'entry/Run-IsolatedHostCase-R4.ps1'])
source=(root/'scripts/run-gates-real-r4.ps1').read_text(encoding='utf8')
a=re.search(r'^# ---- A1.*$',source,re.M);b=re.search(r'^# ---- B1.*$',source,re.M)
if not a or not b:raise ValueError('Part A boundaries changed')
adapted=source[:a.start()]+'# Leader scope: Part A deliberately NOT RUN.\n'+source[b.start():]
adapted=adapted.replace("scope = 'real processes:","scope = 'Leader Part B seven controlled cases only; Part A and real assets not rerun. Original source description:")
path=root/'scripts/run-gates-real-partB-only.ps1';path.write_bytes(adapted.encode('utf8'))
(out/'PART-B-ADAPTATION.json').write_text(json.dumps({'sourceSha256':hashlib.sha256(source.encode()).hexdigest(),
 'adaptedSha256':hashlib.sha256(path.read_bytes()).hexdigest(),'change':'Only remove Part A body, add explicit scope; retain all Part B assertions'},indent=2)+'\n',encoding='utf8')
run('real-partB',['pwsh','-NoProfile','-File',path,'-Root',root])
dest=out/'checks';dest.mkdir(exist_ok=True)
for rel in ('SMALL-FIX-TESTS.json','RUN-GATES-FAULT-R4.json','KILL-ON-CLOSE-R4.json','RUN-GATES-REAL-R4.json'):
    shutil.copyfile(root/'checks'/rel,dest/rel)
for rel in ('checks/gates-fault','checks/kill-on-close','checks/gates-real'):
    src=root/rel
    if src.exists():shutil.copytree(src,out/rel,dirs_exist_ok=False)
print('Targeted checks finished; Part A/assets/full suite not rerun.',flush=True)
