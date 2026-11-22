import subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
adb=r'D:\Android\sdk\platform-tools\adb.exe';serial='emulator-5580';pkg='com.pipocket.pipoc.debug'
files={'events':'files/c2r4-lens/events4.jsonl','sample-after':'files/c2r4-project/sample.ts','lens-session':'files/.pi-lens/sessionstart.log','lens-extension':'files/.pi-lens/extension.log'}
for name,path in files.items():
 args=[adb,'-s',serial,'exec-out','run-as',pkg,'cat',path]
 p=subprocess.run(args,capture_output=True,timeout=30)
 (out/('lens-engine4-'+name+'.stdout')).write_bytes(p.stdout);(out/('lens-engine4-'+name+'.stderr')).write_bytes(p.stderr)
 print(name,p.returncode,len(p.stdout),flush=True)
