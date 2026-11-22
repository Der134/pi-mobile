import hashlib,json,shlex,subprocess,time
from pathlib import Path
out=Path(__file__).resolve().parent
adb=r'D:\Android\sdk\platform-tools\adb.exe'
serial='emulator-5580'; device='/data/local/tmp/pipocket_c2_r4_cli_20261105'
binary=out/'artifacts/ast-grep-build-1'
sample=out/'cli-sample.ts';sample.write_text('const answer = 42;\nconsole.log(answer);\n',encoding='utf-8')
records=[]
def run(name,argv,ok=True):
 p=subprocess.run(argv,capture_output=True,timeout=120)
 (out/('emu-'+name+'.stdout')).write_bytes(p.stdout);(out/('emu-'+name+'.stderr')).write_bytes(p.stderr)
 records.append({'name':name,'argv':argv,'exit':p.returncode})
 (out/'emu-cli-commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
 print(name,p.returncode,flush=True)
 if ok and p.returncode: raise SystemExit(1)
 return p.stdout.decode('utf-8',errors='replace').strip()
def shell(name,command,ok=True):return run(name,[adb,'-s',serial,'shell',command],ok)
name=run('avd-name',[adb,'-s',serial,'emu','avd','name'])
if 'pipocket_c2_r4_manual' not in name:raise SystemExit('emulator identity mismatch')
shell('abi','getprop ro.product.cpu.abilist')
shell('api','getprop ro.build.version.sdk')
shell('mkdir','if [ -e '+shlex.quote(device)+' ]; then exit 9; fi; mkdir '+shlex.quote(device))
run('push-cli',[adb,'-s',serial,'push',str(binary),device+'/ast-grep'])
run('push-sample',[adb,'-s',serial,'push',str(sample),device+'/sample.ts'])
shell('chmod','chmod 755 '+shlex.quote(device+'/ast-grep'))
shell('version',shlex.quote(device+'/ast-grep')+' --version')
shell('search','cd '+shlex.quote(device)+' && ./ast-grep run --pattern '+shlex.quote('console.log($A)')+' --lang ts --json sample.ts')
shell('cleanup','rm -rf '+shlex.quote(device)+' && if [ -e '+shlex.quote(device)+' ]; then exit 2; fi')
print('Only emulator shell execution was tested; app uid and paths not tested.')
