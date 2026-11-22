import json,shlex,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent;adb=r'D:\Android\sdk\platform-tools\adb.exe';pkg='com.pipocket.pipoc.debug';s='emulator-5580'
def run(name,cmd):
 args=[adb,'-s',s,'shell','run-as '+pkg+' sh -c '+shlex.quote(cmd)]
 p=subprocess.run(args,capture_output=True,timeout=30)
 (out/('node-app-'+name+'.stdout')).write_bytes(p.stdout);(out/('node-app-'+name+'.stderr')).write_bytes(p.stderr)
 print(name,p.returncode,p.stdout.decode(errors='replace').strip(),p.stderr.decode(errors='replace').strip(),flush=True)
 return p
path=subprocess.run([adb,'-s',s,'shell','pm path '+pkg],capture_output=True).stdout.decode().strip()[len('package:'):-len('/base.apk')]
node=path+'/lib/arm64/libnode.so'
base='/data/user/0/'+pkg+'/files'
run('app-libs','ls -l '+shlex.quote(base+'/node_libs/libz.so.1'))
run('app-libs-node','LD_LIBRARY_PATH='+shlex.quote(base+'/node_libs')+' '+shlex.quote(node)+' --version')
run('proc-env-filtered',"tr '\\000' '\\n' < /proc/5549/environ | grep '^LD_LIBRARY_PATH='")
