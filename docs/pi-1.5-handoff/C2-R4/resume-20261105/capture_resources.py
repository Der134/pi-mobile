import json,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent;adb=r'D:\Android\sdk\platform-tools\adb.exe';serial='emulator-5580';pkg='com.pipocket.pipoc.debug'
commands={
 'data-size':[adb,'-s',serial,'shell','run-as '+pkg+' du -sk files'],
 'package-size':[adb,'-s',serial,'shell','dumpsys package '+pkg],
 'meminfo':[adb,'-s',serial,'shell','dumpsys meminfo '+pkg],
 'processes':[adb,'-s',serial,'shell','ps -A -o USER,PID,PPID,NAME,ARGS']
}
rows=[]
for name,args in commands.items():
 p=subprocess.run(args,capture_output=True,timeout=60)
 if name=='processes':
  lines=p.stdout.decode(errors='replace').splitlines()
  data=('\n'.join(x for x in lines if pkg in x or 'ndk_translation_program_runner_binfmt_misc_arm64' in x)+'\n').encode()
 else:data=p.stdout
 (out/('resources-'+name+'.stdout')).write_bytes(data);(out/('resources-'+name+'.stderr')).write_bytes(p.stderr)
 rows.append({'name':name,'argv':args,'exit':p.returncode})
 print(name,p.returncode,flush=True)
(out/'resources-commands.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
