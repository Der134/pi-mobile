import hashlib,json,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
task=Path((out/'task-path.txt').read_text(encoding='utf-8').strip())
readelf=Path(r'D:\Android\sdk\ndk\28.2.13676358\toolchains\llvm\prebuilt\windows-x86_64\bin\llvm-readelf.exe')
rows=[]
for name in ['ast-grep','sg']:
 p=task/'build-1/target/aarch64-linux-android/release'/name
 if not p.is_file(): raise SystemExit('Missing '+str(p))
 args=[str(readelf),'--file-header','--program-headers','--dynamic','--notes','--version-info',str(p)]
 proc=subprocess.run(args,capture_output=True)
 (out/(name+'-build1-readelf.stdout')).write_bytes(proc.stdout)
 (out/(name+'-build1-readelf.stderr')).write_bytes(proc.stderr)
 rows.append({'name':name,'path':str(p),'size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'argv':args,'exit':proc.returncode})
(out/'build1-inspection.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
print(json.dumps(rows,indent=2))
