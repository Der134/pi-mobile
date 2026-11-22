import hashlib,json,shlex,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent; adb=r'D:\Android\sdk\platform-tools\adb.exe';serial='emulator-5580';pkg='com.pipocket.pipoc.debug';base='/data/user/0/'+pkg+'/files';stage='/data/local/tmp/c2r4-node-probe-20261105.ts'
rows=[]
def run(n,args,req=True):
 p=subprocess.run(args,capture_output=True,timeout=30)
 (out/('node-stage-'+n+'.stdout')).write_bytes(p.stdout);(out/('node-stage-'+n+'.stderr')).write_bytes(p.stderr)
 rows.append({'name':n,'argv':args,'exit':p.returncode});(out/'node-stage-commands.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
 print(n,p.returncode,flush=True)
 if req and p.returncode:raise SystemExit(1)
 return p.stdout.decode(errors='replace').strip()
def sh(n,cmd):return run(n,[adb,'-s',serial,'shell',cmd])
def ru(n,cmd):return sh(n,'run-as '+pkg+' sh -c '+shlex.quote(cmd))
if 'pipocket_c2_r4_manual' not in run('avd',[adb,'-s',serial,'emu','avd','name']):raise SystemExit('wrong AVD')
sh('not-exists','test ! -e '+shlex.quote(stage))
run('push',[adb,'-s',serial,'push',str(out/'android-node-probe.ts'),stage])
sh('chmod','chmod 644 '+shlex.quote(stage))
ru('copy','cp '+shlex.quote(stage)+' '+shlex.quote(base+'/c2r4-lens/node-probe.ts'))
a=ru('hash','sha256sum '+shlex.quote(base+'/c2r4-lens/node-probe.ts')).split()[0]
if a!=hashlib.sha256((out/'android-node-probe.ts').read_bytes()).hexdigest():raise SystemExit('hash mismatch')
ru('switch','mv '+shlex.quote(base+'/pihome/extensions/c2r4-faux.ts')+' '+shlex.quote(base+'/c2r4-lens/faux-link.disabled')+' && ln -s '+shlex.quote(base+'/c2r4-lens/node-probe.ts')+' '+shlex.quote(base+'/pihome/extensions/c2r4-node-probe.ts'))
sh('cleanup','rm '+shlex.quote(stage)+' && test ! -e '+shlex.quote(stage))
