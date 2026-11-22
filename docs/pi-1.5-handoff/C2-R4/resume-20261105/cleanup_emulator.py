import subprocess,json,time
from pathlib import Path
out=Path(__file__).resolve().parent
adb=r'D:\Android\sdk\platform-tools\adb.exe'; serial='emulator-5580'; pkg='com.pipocket.pipoc.debug'; rows=[]
def run(name,args,timeout=30):
 try:
  x=subprocess.run(args,capture_output=True,timeout=timeout)
  rc=x.returncode;so=x.stdout;se=x.stderr
 except Exception as e:rc=None;so=b'';se=str(e).encode()
 (out/('cleanup-'+name+'.stdout')).write_bytes(so);(out/('cleanup-'+name+'.stderr')).write_bytes(se)
 rows.append({'name':name,'argv':args,'exit':rc})
 (out/'cleanup-emulator-commands.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
 print(name,rc,flush=True)
 return rc,so
rc,so=run('avd-identity',[adb,'-s',serial,'emu','avd','name'])
if rc!=0 or b'pipocket_c2_r4_manual' not in so:raise SystemExit('wrong emulator; abort')
run('final-events4',[adb,'-s',serial,'exec-out','run-as',pkg,'cat','files/c2r4-lens/events4.jsonl'])
run('final-sample',[adb,'-s',serial,'exec-out','run-as',pkg,'cat','files/c2r4-project/sample.ts'])
run('force-stop',[adb,'-s',serial,'shell','am','force-stop',pkg])
run('uninstall-debug',[adb,'-s',serial,'uninstall',pkg],60)
run('kill-owned-avd',[adb,'-s',serial,'emu','kill'],60)
time.sleep(4)
run('devices-after',[adb,'devices','-l'])
