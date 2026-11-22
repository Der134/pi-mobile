import pathlib,json,hashlib,subprocess,shutil,sys,datetime
root=pathlib.Path(sys.argv[1]); shared=pathlib.Path('F:/workspace/pi-mobile'); r3=shared/'docs/pi-1.5-handoff/C1-R3'; out=root/'evidence';out.mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def dump(n,v):(out/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
states={}
for label,p in [('root',shared),('app',shared/'pipocket')]:
 states[label]={}
 for name,args in [('head',['rev-parse','HEAD']),('status',['status','--porcelain=v1','-uall'])]:
  r=subprocess.run(['git','-C',str(p),*args],capture_output=True);(out/(label+'-'+name+'.txt')).write_bytes(r.stdout);states[label][name]=r.stdout.decode('utf8',errors='replace')
 tracked=subprocess.check_output(['git','-C',str(p),'ls-files','-z']).decode().split('\0');dump(label+'-tracked-start.json',[{'path':s,'sha256':sha(p/s)} for s in tracked if s and (p/s).is_file()])
dump('START.json',{'time':datetime.datetime.now(datetime.timezone.utc).isoformat(),'root':str(root),'states':states})
records=json.loads((r3/'SHA256.json').read_text()); mismatches=[]
for x in records:
 p=r3/x['path']; actual=sha(p) if p.exists() else None
 if actual!=x['sha256']:mismatches.append({'path':x['path'],'expected':x['sha256'],'actual':actual})
dump('R3-736-VERIFY.json',{'count':len(records),'mismatches':mismatches});assert len(records)==736 and not mismatches
inputs=[]
for p in [shared/'AGENTS.md',shared/'PROJECT.md',shared/'TODO.md',shared/'MEMORY.md',*r3.rglob('*'),*(shared/'docs/pi-1.5-handoff/lead/C1-R3-review').rglob('*'),*(shared/'docs/pi-1.5-handoff/C3-R3').rglob('*'),*(shared/'docs/pi-1.5-handoff/C2-R4').rglob('*')]:
 if p.is_file():inputs.append({'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)})
dump('INPUTS-START.json',inputs)
repro=root/'repro';repro.mkdir(); shutil.copyfile(r3/'scripts/bootstrap-r3.py',repro/'bootstrap-r3.py')
r=subprocess.run([sys.executable,'-X','utf8',str(repro/'bootstrap-r3.py'),str(shared/'docs/pi-1.5-handoff/C1'),str(shared),str(shared/'docs/pi-1.5-handoff/C1-R2'),str(r3)],capture_output=True);(out/'bootstrap.stdout').write_bytes(r.stdout);(out/'bootstrap.stderr').write_bytes(r.stderr);dump('BOOTSTRAP.json',{'exitCode':r.returncode});print(root);print('bootstrap',r.returncode);print(r.stdout.decode(errors='replace')[-1600:]);print(r.stderr.decode(errors='replace')[-2500:])
