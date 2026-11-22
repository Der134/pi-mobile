import json,shlex,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
adb=r'D:\Android\sdk\platform-tools\adb.exe';serial='emulator-5580';pkg='com.pipocket.pipoc.debug'
base='/data/user/0/'+pkg+'/files/c2r4-lsp'
records=[]
def run(name,args,inputdata=None,timeout=150,required=True):
 try:p=subprocess.run(args,input=inputdata,capture_output=True,timeout=timeout);code=p.returncode;so=p.stdout;se=p.stderr
 except subprocess.TimeoutExpired as e:code=None;so=e.stdout or b'';se=(e.stderr or b'')+b' timeout'
 (out/('android-lsp-'+name+'.stdout')).write_bytes(so);(out/('android-lsp-'+name+'.stderr')).write_bytes(se)
 records.append({'name':name,'argv':args,'exit':code})
 (out/'android-lsp-commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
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
ru('create','if [ -e '+shlex.quote(base)+' ]; then exit 9; fi; mkdir -p '+shlex.quote(base))
ru('transfer','cat > '+shlex.quote(base+'/fixture.tar'),inputdata=(out/'android-lsp-fixture.tar').read_bytes())
ru('unpack','cd '+shlex.quote(base)+' && tar xf fixture.tar && rm fixture.tar')
node=native+'/libnode.so'; env='LD_LIBRARY_PATH='+shlex.quote(base+'/libs')+' HOME='+shlex.quote(base)+' TMPDIR='+shlex.quote(base)+' '
cmd='env '+env+shlex.quote(node)+' '+shlex.quote(base+'/lsp_probe.cjs')+' '+shlex.quote(base+'/typescript-language-server')+' '+shlex.quote(base+'/typescript')+' '+shlex.quote(base+'/probe')
ru('execute',cmd,required=False)
for n in ['result.json','protocol.jsonl','server.stderr']:
 ru('read-'+n,'cat '+shlex.quote(base+'/probe/'+n),required=False)
print('Inspect protocol and business result; runner exit is insufficient.')
