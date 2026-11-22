import hashlib,json,shlex,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent;adb=r'D:\Android\sdk\platform-tools\adb.exe';serial='emulator-5580';pkg='com.pipocket.pipoc.debug';base='/data/user/0/'+pkg+'/files';stage='/data/local/tmp/pipocket_c2r4_probe2'
rows=[]
def run(n,args):
 p=subprocess.run(args,capture_output=True,timeout=50)
 (out/('node2-stage-'+n+'.stdout')).write_bytes(p.stdout);(out/('node2-stage-'+n+'.stderr')).write_bytes(p.stderr)
 rows.append({'name':n,'argv':args,'exit':p.returncode});(out/'node2-stage-commands.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
 print(n,p.returncode,flush=True)
 if p.returncode:raise SystemExit(1)
 return p.stdout.decode(errors='replace').strip()
def sh(n,cmd):return run(n,[adb,'-s',serial,'shell',cmd])
def ru(n,cmd):return sh(n,'run-as '+pkg+' sh -c '+shlex.quote(cmd))
if 'pipocket_c2_r4_manual' not in run('avd',[adb,'-s',serial,'emu','avd','name']):raise SystemExit('wrong AVD')
sh('mkdir','test ! -e '+shlex.quote(stage)+' && mkdir '+shlex.quote(stage)+' && chmod 755 '+shlex.quote(stage))
for n,source,dest in [('extension','android-node-probe2.ts',base+'/c2r4-lens/node-probe2.ts'),('lsp','lsp_probe_android.cjs',base+'/c2r4-lsp-retry/lsp_probe2.cjs')]:
 remote=stage+'/'+source
 run('push-'+n,[adb,'-s',serial,'push',str(out/source),remote])
 sh('mode-'+n,'chmod 644 '+shlex.quote(remote))
 ru('copy-'+n,'cp '+shlex.quote(remote)+' '+shlex.quote(dest))
 actual=ru('hash-'+n,'sha256sum '+shlex.quote(dest)).split()[0]
 if actual!=hashlib.sha256((out/source).read_bytes()).hexdigest():raise SystemExit('hash mismatch')
p=base+'/pihome/extensions/c2r4-node-probe.ts'
ru('switch','rm '+shlex.quote(p)+' && ln -s '+shlex.quote(base+'/c2r4-lens/node-probe2.ts')+' '+shlex.quote(p)+' && ln -s '+shlex.quote(base+'/bin/ast-grep')+' '+shlex.quote(base+'/.pi-lens/tools/node_modules/.bin/ast-grep'))
sh('cleanup','rm -rf '+shlex.quote(stage)+' && test ! -e '+shlex.quote(stage))
