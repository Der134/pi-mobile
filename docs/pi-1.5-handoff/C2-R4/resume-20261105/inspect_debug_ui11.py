import json,struct,subprocess,time
from pathlib import Path
out=Path(__file__).resolve().parent;adb=r'D:\Android\sdk\platform-tools\adb.exe';serial='emulator-5580';pkg='com.pipocket.pipoc.debug'; rows=[]
def run(name,args):
 p=subprocess.run(args,capture_output=True,timeout=90)
 (out/('ui11-'+name+'.stdout')).write_bytes(p.stdout);(out/('ui11-'+name+'.stderr')).write_bytes(p.stderr)
 rows.append({'name':name,'argv':args,'exit':p.returncode})
 (out/'ui11-commands.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
 print(name,p.returncode,flush=True)
 if p.returncode:raise SystemExit(1)
 return p.stdout
x=run('avd',[adb,'-s',serial,'emu','avd','name'])
if b'pipocket_c2_r4_manual' not in x:raise SystemExit('wrong emulator')
run('start',[adb,'-s',serial,'shell','am start -W -n '+pkg+'/com.pipocket.pipocket.MainActivity'])
focus=run('focus',[adb,'-s',serial,'shell','dumpsys window'])
matches=[x for x in focus.decode(errors='replace').splitlines() if 'mCurrentFocus' in x]
print('focus',matches,flush=True)
if not any(pkg in x for x in matches):raise SystemExit('wrong foreground')
p=run('screenshot',[adb,'-s',serial,'exec-out','screencap','-p'])
if p[:8]!=b'\x89PNG\r\n\x1a\n':raise SystemExit('invalid screenshot')
w,h=struct.unpack('>II',p[16:24]);print('dimensions',w,h,flush=True)
if (w,h)!=(1080,1920):raise SystemExit('unexpected screenshot dimensions')
run('dump',[adb,'-s',serial,'shell','uiautomator dump /sdcard/c2r4-ui.xml'])
run('xml',[adb,'-s',serial,'shell','cat /sdcard/c2r4-ui.xml'])