import json,shlex,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent;task=Path((out/'task-path.txt').read_text(encoding='utf-8').strip());info=json.loads((out/'lens-patch2-check2.json').read_text())
candidate=task/'lens-patch2-check2/dist/index.js';adb=r'D:\Android\sdk\platform-tools\adb.exe';serial='emulator-5580';pkg='com.pipocket.pipoc.debug';base='/data/user/0/'+pkg+'/files';stage='/data/local/tmp/c2r4-lens-patch.js'
dst=base+'/c2r4-lens/npm/node_modules/pi-lens/dist/index.js'; rows=[]
def run(n,args):
 p=subprocess.run(args,capture_output=True,timeout=60)
 (out/('candidate-stage-'+n+'.stdout')).write_bytes(p.stdout);(out/('candidate-stage-'+n+'.stderr')).write_bytes(p.stderr)
 rows.append({'name':n,'argv':args,'exit':p.returncode});(out/'candidate-stage-commands.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
 print(n,p.returncode,flush=True)
 if p.returncode:raise SystemExit(1)
 return p.stdout.decode(errors='replace').strip()
def sh(n,cmd):return run(n,[adb,'-s',serial,'shell',cmd])
def ru(n,cmd):return sh(n,'run-as '+pkg+' sh -c '+shlex.quote(cmd))
if 'pipocket_c2_r4_manual' not in run('avd',[adb,'-s',serial,'emu','avd','name']):raise SystemExit('wrong AVD')
before=ru('original-hash','sha256sum '+shlex.quote(dst)).split()[0]
if before!=info['original_sha256']:raise SystemExit('installed lens not fixed original')
sh('check','test ! -e '+shlex.quote(stage))
run('push',[adb,'-s',serial,'push',str(candidate),stage])
sh('chmod','chmod 644 '+shlex.quote(stage))
ru('install','cp '+shlex.quote(dst)+' '+shlex.quote(dst+'.c2-original')+' && cp '+shlex.quote(stage)+' '+shlex.quote(dst)+' && ln -s ../typescript/bin/tsc '+shlex.quote(base+'/.pi-lens/tools/node_modules/.bin/tsc'))
after=ru('candidate-hash','sha256sum '+shlex.quote(dst)).split()[0]
if after!=info['candidate_sha256']:raise SystemExit('candidate mismatch')
sh('cleanup','rm '+shlex.quote(stage)+' && test ! -e '+shlex.quote(stage))
print('Candidate installed only in isolated debug fixture; no shared package changed.')
