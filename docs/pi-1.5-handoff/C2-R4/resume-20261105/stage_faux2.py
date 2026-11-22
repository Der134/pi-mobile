import hashlib,json,shlex,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent;adb=r'D:\Android\sdk\platform-tools\adb.exe';serial='emulator-5580';pkg='com.pipocket.pipoc.debug';base='/data/user/0/'+pkg+'/files';stage='/data/local/tmp/c2r4-faux2.ts'
rows=[]
def run(n,args):
 p=subprocess.run(args,capture_output=True,timeout=30)
 (out/('faux2-stage-'+n+'.stdout')).write_bytes(p.stdout);(out/('faux2-stage-'+n+'.stderr')).write_bytes(p.stderr)
 rows.append({'name':n,'argv':args,'exit':p.returncode});(out/'faux2-stage-commands.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
 print(n,p.returncode,flush=True)
 if p.returncode:raise SystemExit(1)
 return p.stdout.decode(errors='replace').strip()
def sh(n,cmd):return run(n,[adb,'-s',serial,'shell',cmd])
def ru(n,cmd):return sh(n,'run-as '+pkg+' sh -c '+shlex.quote(cmd))
if 'pipocket_c2_r4_manual' not in run('avd',[adb,'-s',serial,'emu','avd','name']):raise SystemExit('wrong AVD')
sh('empty','test ! -e '+shlex.quote(stage))
run('push',[adb,'-s',serial,'push',str(out/'android-faux2.ts'),stage])
sh('chmod','chmod 644 '+shlex.quote(stage))
dest=base+'/c2r4-lens/faux2.ts'
ru('copy','cp '+shlex.quote(stage)+' '+shlex.quote(dest))
actual=ru('hash','sha256sum '+shlex.quote(dest)).split()[0]
if actual!=hashlib.sha256((out/'android-faux2.ts').read_bytes()).hexdigest():raise SystemExit('hash mismatch')
ru('switch','rm '+shlex.quote(base+'/pihome/extensions/c2r4-node-probe.ts')+' && ln -s '+shlex.quote(dest)+' '+shlex.quote(base+'/pihome/extensions/c2r4-faux2.ts'))
sh('cleanup','rm '+shlex.quote(stage)+' && test ! -e '+shlex.quote(stage))
