import pathlib,xml.etree.ElementTree as E,subprocess,time,json
out=pathlib.Path(__file__).parent/'phone-c1-manual'
base=[r'D:\Android\sdk\platform-tools\adb.exe','-s','3B1647011PA00000']
files=sorted(out.glob('manual-input-*.xml'),key=lambda p:int(p.stem.split('-')[-1]))
if not files or time.time()-files[-1].stat().st_mtime>10:raise SystemExit('no fresh tree')
tree=E.parse(files[-1]);edits=[n for n in tree.iter('node') if n.attrib.get('class')=='android.widget.EditText' and n.attrib.get('focused')=='true']
if len(edits)!=1 or edits[0].attrib.get('text',''):raise SystemExit('composer nonempty or not focused; no input')
def focus():
 p=subprocess.run(base+['shell','dumpsys','window'],capture_output=True,text=True)
 return next((l for l in p.stdout.splitlines() if 'mCurrentFocus=' in l),'')
def send(args):
 if 'com.pipocket.pipoc.debug' not in focus():raise RuntimeError('foreground changed')
 p=subprocess.run(base+['shell','input']+args,capture_output=True,text=True)
 if p.returncode:raise RuntimeError('key event failed '+repr(args))
steps=[['keycombination','KEYCODE_SHIFT_LEFT','KEYCODE_C'],['keyevent','KEYCODE_1'],['keycombination','KEYCODE_SHIFT_LEFT','KEYCODE_MINUS'],['keycombination','KEYCODE_SHIFT_LEFT','KEYCODE_R'],['keyevent','KEYCODE_2','KEYCODE_SPACE'],['keyevent','KEYCODE_S','KEYCODE_U','KEYCODE_C','KEYCODE_C','KEYCODE_E','KEYCODE_S','KEYCODE_S','KEYCODE_SPACE']]
log={'initial_snapshot':files[-1].name,'steps':steps,'result':'started'}
(out/'keyboard-combinations.json').write_text(json.dumps(log,indent=2),encoding='utf8')
try:
 for step in steps:send(step)
 log['result']='events-sent; test harness must validate exact composer text'
except Exception as e:log.update(result='stopped',error=repr(e))
(out/'keyboard-combinations.json').write_text(json.dumps(log,indent=2),encoding='utf8')
print(log['result'])
