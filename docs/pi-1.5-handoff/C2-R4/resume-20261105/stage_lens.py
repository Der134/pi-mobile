import json,shlex,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent;adb=r'D:\Android\sdk\platform-tools\adb.exe';serial='emulator-5580';pkg='com.pipocket.pipoc.debug'
base='/data/user/0/'+pkg+'/files'; staging='/data/local/tmp/pipocket_c2r4_lens_20261105'; target=base+'/c2r4-lens'
records=[]
def run(name,args,required=True,timeout=150):
 p=subprocess.run(args,capture_output=True,timeout=timeout)
 (out/('lens-stage-'+name+'.stdout')).write_bytes(p.stdout);(out/('lens-stage-'+name+'.stderr')).write_bytes(p.stderr)
 records.append({'name':name,'argv':args,'exit':p.returncode});(out/'lens-stage-commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
 print(name,p.returncode,flush=True)
 if required and p.returncode:raise SystemExit(name+' failed')
 return p.stdout.decode('utf-8',errors='replace').strip()
def sh(name,cmd,**kw):return run(name,[adb,'-s',serial,'shell',cmd],**kw)
def ru(name,cmd,**kw):return sh(name,'run-as '+pkg+' sh -c '+shlex.quote(cmd),**kw)
avd=run('avd',[adb,'-s',serial,'emu','avd','name'])
if 'pipocket_c2_r4_manual' not in avd:raise SystemExit('wrong emulator')
path=sh('package-path','pm path '+pkg).splitlines()[0]
if not path.startswith('package:') or not path.endswith('/base.apk'):raise SystemExit('bad package path')
native=path[len('package:'):-len('/base.apk')]+'/lib/arm64'
ps=sh('processes','ps -A -o USER,PID,PPID,NAME,ARGS')
if 'ndk_translation_program_runner_binfmt_misc_arm64' in ps and pkg in ps:raise SystemExit('engine may still be running; inspect processes')
sh('staging','if [ -e '+shlex.quote(staging)+' ]; then exit 9; fi; mkdir '+shlex.quote(staging)+' && chmod 755 '+shlex.quote(staging))
run('push',[adb,'-s',serial,'push',str(out/'android-lens-fixture.tar'),staging+'/fixture.tar'])
sh('mode','chmod 644 '+shlex.quote(staging+'/fixture.tar'))
ru('make-target','if [ -e '+shlex.quote(target)+' ]; then exit 9; fi; mkdir '+shlex.quote(target))
ru('copy','cp '+shlex.quote(staging+'/fixture.tar')+' '+shlex.quote(target+'/fixture.tar'))
actual=ru('hash','sha256sum '+shlex.quote(target+'/fixture.tar')).split()[0]
expected=json.loads((out/'android-lens-fixture.json').read_text())['sha256']
if actual!=expected:raise SystemExit('hash mismatch')
ru('unpack','cd '+shlex.quote(target)+' && tar xf fixture.tar && tar xzf fixed-npm.tgz && rm fixture.tar fixed-npm.tgz',timeout=240)
setup=' && '.join([
 'test ! -e '+shlex.quote(base+'/sample.ts'),
 'test ! -e '+shlex.quote(base+'/bin/ast-grep'),
 'test ! -e '+shlex.quote(base+'/pihome/extensions/c2r4-faux.ts'),
 'test ! -e '+shlex.quote(base+'/pihome/extensions/c2r4-lens.js'),
 'mkdir -p '+shlex.quote(base+'/pihome/extensions')+' '+shlex.quote(base+'/bin')+' '+shlex.quote(base+'/.pi-lens/tools/node_modules/.bin'),
 'ln -s '+shlex.quote(native+'/libast_grep.so')+' '+shlex.quote(base+'/bin/ast-grep'),
 'cp -r '+shlex.quote(base+'/c2r4-lsp-retry/typescript')+' '+shlex.quote(base+'/.pi-lens/tools/node_modules/typescript'),
 'cp -r '+shlex.quote(base+'/c2r4-lsp-retry/typescript-language-server')+' '+shlex.quote(base+'/.pi-lens/tools/node_modules/typescript-language-server'),
 'chmod 755 '+shlex.quote(base+'/.pi-lens/tools/node_modules/typescript-language-server/lib/cli.mjs'),
 'ln -s ../typescript-language-server/lib/cli.mjs '+shlex.quote(base+'/.pi-lens/tools/node_modules/.bin/typescript-language-server'),
 'printf '+shlex.quote('export function alpha(value: number): number { return value; }\nconst answer: string = 42;\nconst first = alpha(1);\nconst second = alpha(2);\n')+' > '+shlex.quote(base+'/sample.ts'),
 'ln -s '+shlex.quote(target+'/android-faux.ts')+' '+shlex.quote(base+'/pihome/extensions/c2r4-faux.ts'),
 'ln -s '+shlex.quote(target+'/npm/node_modules/pi-lens/dist/index.js')+' '+shlex.quote(base+'/pihome/extensions/c2r4-lens.js')])
ru('setup',setup,timeout=120)
sh('cleanup-staging','rm -rf '+shlex.quote(staging)+' && test ! -e '+shlex.quote(staging))
print('fixture staged for EngineService')
