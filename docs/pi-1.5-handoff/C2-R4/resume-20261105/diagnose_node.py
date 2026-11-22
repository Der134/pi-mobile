import json,shlex,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent;adb=r'D:\Android\sdk\platform-tools\adb.exe';serial='emulator-5580';pkg='com.pipocket.pipoc.debug'
base='/data/user/0/'+pkg+'/files/c2r4-lsp-retry'
r=subprocess.run([adb,'-s',serial,'shell','pm path '+pkg],capture_output=True);path=r.stdout.decode().strip();native=path[len('package:'):-len('/base.apk')]+'/lib/arm64'
ld=base+'/libs';node=native+'/libnode.so';link=base+'/node'
tests={
 'setup-link':'ln -s '+shlex.quote(node)+' '+shlex.quote(link),
 'native-direct':'LD_LIBRARY_PATH='+shlex.quote(ld)+' '+shlex.quote(node)+' --version',
 'symlink':'LD_LIBRARY_PATH='+shlex.quote(ld)+' '+shlex.quote(link)+' --version',
 'exported':'export LD_LIBRARY_PATH='+shlex.quote(ld)+'; '+shlex.quote(link)+' --version',
 'explicit-linker':'export LD_LIBRARY_PATH='+shlex.quote(ld)+'; /system/bin/linker64 '+shlex.quote(node)+' --version'}
records=[]
for name,cmd in tests.items():
 args=[adb,'-s',serial,'shell','run-as '+pkg+' sh -c '+shlex.quote(cmd)]
 p=subprocess.run(args,capture_output=True,timeout=30)
 (out/('node-diag-'+name+'.stdout')).write_bytes(p.stdout);(out/('node-diag-'+name+'.stderr')).write_bytes(p.stderr)
 records.append({'name':name,'argv':args,'exit':p.returncode})
 print(name,p.returncode,p.stdout.decode(errors='replace').strip(),p.stderr.decode(errors='replace').strip(),flush=True)
(out/'node-diag-commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
