import json,shlex,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
adb=r'D:\Android\sdk\platform-tools\adb.exe';pkg='com.pipocket.pipoc.debug'
base='/data/user/0/'+pkg+'/files/c2r4-lsp-retry'
tests={'labels':'ls -lZ '+shlex.quote(base+'/libs/libz.so.1')+' '+shlex.quote(base+'/libs'),
'ld-env':'LD_LIBRARY_PATH='+shlex.quote(base+'/libs')+' /system/bin/printenv LD_LIBRARY_PATH',
'library-hash':'sha256sum '+shlex.quote(base+'/libs/libz.so.1')}
records=[]
for name,cmd in tests.items():
 argv=[adb,'-s','emulator-5580','shell','run-as '+pkg+' sh -c '+shlex.quote(cmd)]
 p=subprocess.run(argv,capture_output=True,timeout=20)
 (out/('lsp-diag-'+name+'.stdout')).write_bytes(p.stdout);(out/('lsp-diag-'+name+'.stderr')).write_bytes(p.stderr)
 records.append({'name':name,'argv':argv,'exit':p.returncode})
 print(name,p.returncode,p.stdout.decode(errors='replace'),p.stderr.decode(errors='replace'))
(out/'lsp-diag-commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
