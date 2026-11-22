import pathlib,xml.etree.ElementTree as E,subprocess,time,json
out=pathlib.Path(__file__).parent/'phone-c1-manual'
files=sorted(out.glob('manual-input-*.xml'),key=lambda p:int(p.stem.split('-')[-1]))
if not files or time.time()-files[-1].stat().st_mtime>10:raise SystemExit('no fresh tree')
edits=[n for n in E.parse(files[-1]).iter('node') if n.attrib.get('class')=='android.widget.EditText' and n.attrib.get('focused')=='true']
if len(edits)!=1 or edits[0].attrib.get('text','')!='C1_R2 Success ':raise SystemExit('unexpected composer text; no change')
base=[r'D:\Android\sdk\platform-tools\adb.exe','-s','3B1647011PA00000']
def send(args):
 f=subprocess.run(base+['shell','dumpsys','window'],capture_output=True,text=True)
 if 'com.pipocket.pipoc.debug' not in next((l for l in f.stdout.splitlines() if 'mCurrentFocus=' in l),''):raise RuntimeError('foreground changed')
 p=subprocess.run(base+['shell','input']+args,capture_output=True)
 if p.returncode:raise RuntimeError('key event failed')
steps=[['keyevent','KEYCODE_MOVE_END'],['keyevent']+['KEYCODE_DPAD_LEFT']*7,['keyevent','KEYCODE_DEL'],['keyevent','KEYCODE_S']]
r={'snapshot':files[-1].name,'steps':steps}
try:
 for x in steps:send(x)
 r['status']='sent; awaiting exact text verification'
except Exception as e:r.update(status='failed',error=repr(e))
(out/'keyboard-correction.json').write_text(json.dumps(r,indent=2),encoding='utf8')
print(r['status'])
