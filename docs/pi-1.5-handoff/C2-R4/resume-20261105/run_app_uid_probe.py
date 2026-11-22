import hashlib,json,shlex,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
apk=out/'app-c2-cli-probe-debug.apk'
adb=r'D:\Android\sdk\platform-tools\adb.exe'; serial='emulator-5580'; pkg='com.pipocket.pipoc.debug'
records=[]
def run(name,args,required=True):
 p=subprocess.run(args,capture_output=True,timeout=150)
 (out/('app-emu-'+name+'.stdout')).write_bytes(p.stdout);(out/('app-emu-'+name+'.stderr')).write_bytes(p.stderr)
 records.append({'name':name,'argv':args,'exit':p.returncode})
 (out/'app-emu-commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
 print(name,p.returncode,flush=True)
 if required and p.returncode:raise SystemExit('failed '+name)
 return p.stdout.decode('utf-8',errors='replace').strip()
def adbsh(name,command,required=True):return run(name,[adb,'-s',serial,'shell',command],required)
name=run('avd-name',[adb,'-s',serial,'emu','avd','name'])
if 'pipocket_c2_r4_manual' not in name:raise SystemExit('wrong emulator')
packages=adbsh('before-packages','pm list packages '+shlex.quote(pkg))
if 'package:'+pkg in packages:raise SystemExit('debug package already installed; refusing replacement')
run('install',[adb,'-s',serial,'install',str(apk)])
path=adbsh('package-path','pm path '+pkg).splitlines()[0]
if not path.startswith('package:') or not path.endswith('/base.apk'):raise SystemExit('unexpected package path')
native=path[len('package:'):-len('/base.apk')]+'/lib/arm64'
def ru(name,cmd,required=True):return adbsh(name,'run-as '+pkg+' sh -c '+shlex.quote(cmd),required)
ru('identity','id; pwd; ls -l '+shlex.quote(native+'/libast_grep.so'))
ru('installed-hash','sha256sum '+shlex.quote(native+'/libast_grep.so'))
ru('native-version',shlex.quote(native+'/libast_grep.so')+' --version')
ru('setup','mkdir -p files/c2r4-cli/bin && ln -s '+shlex.quote(native+'/libast_grep.so')+' files/c2r4-cli/bin/ast-grep && printf '+shlex.quote('const a = 42;\nconsole.log(a);\n')+' > files/c2r4-cli/sample.ts')
ru('symlink-version','files/c2r4-cli/bin/ast-grep --version')
ru('symlink-search','cd files/c2r4-cli && bin/ast-grep run --pattern '+shlex.quote('console.log($A)')+' --lang ts --json sample.ts')
ru('copy-exec','cp '+shlex.quote(native+'/libast_grep.so')+' files/c2r4-cli/copied && chmod 700 files/c2r4-cli/copied && files/c2r4-cli/copied --version',False)
print('debug app retained temporarily for isolated lens testing')
