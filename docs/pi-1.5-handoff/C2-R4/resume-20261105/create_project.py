import json,shlex,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent;adb=r'D:\Android\sdk\platform-tools\adb.exe';serial='emulator-5580';pkg='com.pipocket.pipoc.debug';base='/data/user/0/'+pkg+'/files';proj=base+'/c2r4-project'
cmd='test ! -e '+shlex.quote(proj)+' && mkdir '+shlex.quote(proj)+' && cp '+shlex.quote(base+'/sample.ts')+' '+shlex.quote(proj+'/sample.ts')
args=[adb,'-s',serial,'shell','run-as '+pkg+' sh -c '+shlex.quote(cmd)]
p=subprocess.run(args,capture_output=True,timeout=30);(out/'project-create.stdout').write_bytes(p.stdout);(out/'project-create.stderr').write_bytes(p.stderr)
(out/'project-create.json').write_text(json.dumps({'argv':args,'exit':p.returncode,'project':proj},indent=2),encoding='utf-8')
print('project-create',p.returncode)
if p.returncode:raise SystemExit(1)
