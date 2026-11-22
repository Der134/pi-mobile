import json
from pathlib import Path
import shlex
import subprocess

out=Path(__file__).resolve().parent
serial=json.loads((out/'avd-run.json').read_text())['serial']
adb=r'D:\Android\sdk\platform-tools\adb.exe'
pkg='com.pipocket.pipoc.debug'
rows=[]
def run(name,args):
    p=subprocess.run(args,capture_output=True,timeout=90)
    (out/('native-cli-'+name+'.stdout')).write_bytes(p.stdout)
    (out/('native-cli-'+name+'.stderr')).write_bytes(p.stderr)
    rows.append({'name':name,'argv':args,'exit':p.returncode})
    (out/'native-cli-commands.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
    print(name,p.returncode,flush=True)
    return p.stdout.decode(errors='replace').strip(),p.returncode
avd,code=run('avd',[adb,'-s',serial,'emu','avd','name'])
if code or avd.splitlines()[0]!='pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
apk,code=run('package',[adb,'-s',serial,'shell','pm','path',pkg])
if code or not apk.startswith('package:') or not apk.endswith('/base.apk'): raise RuntimeError('unexpected package path')
native=apk[len('package:'):-len('/base.apk')]+'/lib/arm64/libast_grep.so'
root='/data/data/'+pkg+'/files/c2r5-matrix'
def ru(name,cmd): return run(name,[adb,'-s',serial,'shell','run-as '+pkg+' sh -c '+shlex.quote(cmd)])
ru('identity','ls -l '+shlex.quote(native)+' '+shlex.quote('/data/data/'+pkg+'/files/bin/ast-grep')+' && sha256sum '+shlex.quote(native))
ru('version',shlex.quote(native)+' --version')
ru('search',shlex.quote(native)+' run --pattern '+shlex.quote('alpha($$$ARGS)')+' --lang ts --json '+shlex.quote(root+'/sample.ts'))
