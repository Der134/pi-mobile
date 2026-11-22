import pathlib
out=pathlib.Path(__file__).parent;dest=out/'final-ui'
s=(out/'phone_c1_manual.py').read_text(encoding='utf8')
s=s.replace("OUT=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3-R3')","OUT=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3-R3\final-ui')")
s=s.replace("'pipocket-C3-R3-debug.apk'","'pipocket-C3-R3-final-debug.apk'")
s=s.replace("'phone-c1-manual'","'phone-c1-final-success'")
s=s.replace("OUT/'c1-device-fixture","OUT.parent/'c1-device-fixture")
start=s.index(" tap('',cls='android.widget.EditText')\n print('WAITING_FOR_MANUAL_PROBE")
end=s.index(" tap('发送')",start)
replacement=""" ime=text(['shell','settings','get','secure','default_input_method']).strip()
 if ime!='com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME':raise RuntimeError('Gboard not active; preserve current IME')
 tap('',cls='android.widget.EditText')
 for keys in [
   ['keycombination','KEYCODE_SHIFT_LEFT','KEYCODE_C'],
   ['keyevent','KEYCODE_1'],
   ['keycombination','KEYCODE_SHIFT_LEFT','KEYCODE_MINUS'],
   ['keycombination','KEYCODE_SHIFT_LEFT','KEYCODE_R'],
   ['keyevent','KEYCODE_2','KEYCODE_SPACE'],
   ['keyevent','KEYCODE_S','KEYCODE_U','KEYCODE_C','KEYCODE_C','KEYCODE_E','KEYCODE_S','KEYCODE_S','KEYCODE_SPACE']]:
  guard();call(['shell','input',*keys])
 nodes=ui('typed-probe')
 edits=[n for n in nodes if n.attrib.get('class')=='android.widget.EditText' and n.attrib.get('focused')=='true']
 if len(edits)!=1:raise RuntimeError('composer focus missing')
 entered=edits[0].attrib.get('text','')
 if entered=='C1_R2 Success ':
  for keys in [['keyevent','KEYCODE_MOVE_END'],['keyevent']+['KEYCODE_DPAD_LEFT']*7,['keyevent','KEYCODE_DEL'],['keyevent','KEYCODE_S']]:
   guard();call(['shell','input',*keys])
  nodes=ui('corrected-probe')
  edits=[n for n in nodes if n.attrib.get('class')=='android.widget.EditText']
  if len(edits)!=1:raise RuntimeError('composer not unique after correction')
  entered=edits[0].attrib.get('text','')
 (DEV/'prompt-observed.txt').write_text(entered,encoding='utf8')
 if entered.strip()!='C1_R2 success':raise RuntimeError('exact probe unavailable; no request sent')
"""
s=s[:start]+replacement+s[end:]
needle=" if not found:raise RuntimeError('final response not observed')\n (DEV/'success.json')"
replace=""" if not found:raise RuntimeError('final response not observed')
 for i in range(5):
  ui('review-scroll-'+str(i))
  guard();call(['shell','input','swipe','600','650','600','1200','450']);time.sleep(.4)
 paths=text(['shell','run-as',PKG,'find','files/pihome/sessions','-type','f','-name','*.jsonl'],required=False).splitlines()
 paths=[p.strip() for p in paths if p.startswith('files/pihome/sessions/') and p.endswith('.jsonl') and '..' not in p]
 (DEV/'session-paths.json').write_text(json.dumps(paths,indent=2),encoding='utf8')
 for i,p in enumerate(paths):
  (DEV/('session-'+str(i)+'.jsonl')).write_text(ascat(p,required=False),encoding='utf8')
 (DEV/'success.json')"""
if needle not in s:raise RuntimeError('success anchor')
s=s.replace(needle,replace)
(dest/'phone_c1_final_success.py').write_text(s,encoding='utf8')
n=(out/'phone_owned_notification.py').read_text(encoding='utf8').replace("'phone-c1-owned'","'phone-c1-final-success'")
(dest/'phone_final_notification.py').write_text(n,encoding='utf8')
cl=(out/'cleanup_device_temp.py').read_text(encoding='utf8').replace("('phone-c1-success','phone-c1-scroll')","('phone-c1-final-success',)").replace("'pipocket-C3-R3-debug.apk'","'pipocket-C3-R3-final-debug.apk'")
(dest/'cleanup_final_device_temp.py').write_text(cl,encoding='utf8')
