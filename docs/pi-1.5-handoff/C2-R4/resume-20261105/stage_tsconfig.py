import json,shlex,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent;adb=r'D:\Android\sdk\platform-tools\adb.exe';pkg='com.pipocket.pipoc.debug'
path='/data/user/0/'+pkg+'/files/c2r4-project/tsconfig.json'
data=json.dumps({'compilerOptions':{'strict':True,'noEmit':True},'include':['sample.ts']})+'\n'
cmd='test ! -e '+shlex.quote(path)+' && printf %s '+shlex.quote(data)+' > '+shlex.quote(path)
args=[adb,'-s','emulator-5580','shell','run-as '+pkg+' sh -c '+shlex.quote(cmd)]
p=subprocess.run(args,capture_output=True,timeout=30)
(out/'tsconfig-stage.stdout').write_bytes(p.stdout);(out/'tsconfig-stage.stderr').write_bytes(p.stderr)
(out/'tsconfig-stage.json').write_text(json.dumps({'argv':args,'exit':p.returncode,'content':data},indent=2),encoding='utf-8')
print('tsconfig',p.returncode)
if p.returncode:raise SystemExit(1)
