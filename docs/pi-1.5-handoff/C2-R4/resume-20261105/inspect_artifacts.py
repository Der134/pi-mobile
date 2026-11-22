import hashlib,json,shutil,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
task=Path((out/'task-path.txt').read_text(encoding='utf-8').strip())
results=json.loads((out/'build-driver-results.json').read_text(encoding='utf-8'))
if len(results)!=2 or any(r['exit']!=0 for r in results): raise SystemExit('two successful builds required')
readelf=Path(r'D:\Android\sdk\ndk\28.2.13676358\toolchains\llvm\prebuilt\windows-x86_64\bin\llvm-readelf.exe')
artifact=out/'artifacts'; artifact.mkdir(exist_ok=False)
rows=[]
for n in (1,2):
 for binary in ('ast-grep','sg'):
  p=task/('build-'+str(n))/'target/aarch64-linux-android/release'/binary
  if not p.is_file(): raise SystemExit('missing '+str(p))
  dest=artifact/(binary+'-build-'+str(n))
  shutil.copyfile(p,dest)
  sha=hashlib.sha256(dest.read_bytes()).hexdigest()
  arg=[str(readelf),'--file-header','--program-headers','--dynamic','--notes','--version-info',str(dest)]
  proc=subprocess.run(arg,capture_output=True)
  name=binary+'-build-'+str(n)
  (artifact/(name+'.readelf.stdout')).write_bytes(proc.stdout)
  (artifact/(name+'.readelf.stderr')).write_bytes(proc.stderr)
  rows.append({'build':n,'binary':binary,'bytes':dest.stat().st_size,'sha256':sha,'readelf_argv':arg,'readelf_exit':proc.returncode})
(out/'artifact-inspection.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
print(json.dumps(rows,indent=2))
