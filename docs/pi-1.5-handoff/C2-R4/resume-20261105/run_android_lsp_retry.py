import json,shlex,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
adb=r'D:\Android\sdk\platform-tools\adb.exe';serial='emulator-5580';pkg='com.pipocket.pipoc.debug'
base='/data/user/0/'+pkg+'/files/c2r4-lsp-retry'
staging='/data/local/tmp/pipocket_c2r4_lsp_20261105'
records=[]
def run(name,args,timeout=150,required=True):
 try:p=subprocess.run(args,capture_output=True,timeout=timeout);code=p.returncode;so=p.stdout;se=p.stderr
 except subprocess.TimeoutExpired as e:code=None;so=e.stdout or b'';se=(e.stderr or b'')+b' timeout'
 (out/('android-lsp-retry-'+name+'.stdout')).write_bytes(so);(out/('android-lsp-retry-'+name+'.stderr')).write_bytes(se)
 records.append({'name':name,'argv':args,'exit':code})
 (out/'android-lsp-retry-commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
 print(name,code,flush=True)
 if required and code!=0:raise SystemExit(1)
 return so.decode('utf-8',errors='replace').strip()
def shell(name,cmd,**kw):return run(name,[adb,'-s',serial,'shell',cmd],**kw)
def ru(name,cmd,**kw):return shell(name,'run-as '+pkg+' sh -c '+shlex.quote(cmd),**kw)
avd=run('avd-name',[adb,'-s',serial,'emu','avd','name'])
if 'pipocket_c2_r4_manual' not in avd:raise SystemExit('wrong emulator')
path=shell('package-path','pm path '+pkg).splitlines()[0]
if not path.startswith('package:') or not path.endswith('/base.apk'):raise SystemExit('bad package path')
native=path[len('package:'):-len('/base.apk')]+'/lib/arm64'
shell('staging','if [ -e '+shlex.quote(staging)+' ]; then exit 9; fi; mkdir '+shlex.quote(staging)+' && chmod 755 '+shlex.quote(staging))
run('push',[adb,'-s',serial,'push',str(out/'android-lsp-fixture.tar'),staging+'/fixture.tar'])
shell('mode','chmod 644 '+shlex.quote(staging+'/fixture.tar'))
ru('create','if [ -e '+shlex.quote(base)+' ]; then exit 9; fi; mkdir -p '+shlex.quote(base))
ru('copy','cp '+shlex.quote(staging+'/fixture.tar')+' '+shlex.quote(base+'/fixture.tar'))
actual=ru('hash','sha256sum '+shlex.quote(base+'/fixture.tar')).split()[0]
expected=json.loads((out/'android-lsp-fixture.json').read_text(encoding='utf-8'))['sha256']
if actual!=expected:raise SystemExit('transfer hash mismatch')
ru('unpack','cd '+shlex.quote(base)+' && tar xf fixture.tar && rm fixture.tar')
node=native+'/libnode.so'; env='LD_LIBRARY_PATH='+shlex.quote(base+'/libs')+' HOME='+shlex.quote(base)+' TMPDIR='+shlex.quote(base)+' '
cmd='env '+env+shlex.quote(node)+' '+shlex.quote(base+'/lsp_probe.cjs')+' '+shlex.quote(base+'/typescript-language-server')+' '+shlex.quote(base+'/typescript')+' '+shlex.quote(base+'/probe')
ru('execute',cmd,required=False)
for n in ['result.json','protocol.jsonl','server.stderr']:
 ru('read-'+n,'cat '+shlex.quote(base+'/probe/'+n),required=False)
shell('cleanup-staging','rm -rf '+shlex.quote(staging)+' && if [ -e '+shlex.quote(staging)+' ]; then exit 2; fi')
print('Inspect protocol and business result; runner exit is insufficient.')
