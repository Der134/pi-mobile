import pathlib
out=pathlib.Path(__file__).parent
s=(out/'phone_c1_trace_success.py').read_text(encoding='utf8')
s=s.replace("'phone-c1-trace-success'","'phone-c1-trace-abort'")
start=s.index(" ime=text(['shell','settings','get','secure','default_input_method']).strip()")
end=s.index('\nfailed=False;server=None;reverse_set=False',start)
block=""" def send_probe(mode):
  ime=text(['shell','settings','get','secure','default_input_method']).strip()
  if ime!='com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME':raise RuntimeError('Gboard not active')
  tap('',cls='android.widget.EditText')
  for keys in [['keycombination','KEYCODE_SHIFT_LEFT','KEYCODE_C'],['keyevent','KEYCODE_1'],
      ['keycombination','KEYCODE_SHIFT_LEFT','KEYCODE_MINUS'],['keycombination','KEYCODE_SHIFT_LEFT','KEYCODE_R'],
      ['keyevent','KEYCODE_2','KEYCODE_SPACE'],['keyevent']+['KEYCODE_'+c.upper() for c in mode]+['KEYCODE_SPACE']]:
   guard();call(['shell','input',*keys])
  nodes=ui('typed-'+mode)
  edits=[n for n in nodes if n.attrib.get('class')=='android.widget.EditText' and n.attrib.get('focused')=='true']
  if len(edits)!=1:raise RuntimeError('composer focus missing')
  entered=edits[0].attrib.get('text','')
  if entered=='C1_R2 '+mode.capitalize()+' ':
   for keys in [['keyevent','KEYCODE_MOVE_END'],['keyevent']+['KEYCODE_DPAD_LEFT']*len(mode),['keyevent','KEYCODE_DEL'],['keyevent','KEYCODE_'+mode[0].upper()]]:
    guard();call(['shell','input',*keys])
   nodes=ui('corrected-'+mode)
   edits=[n for n in nodes if n.attrib.get('class')=='android.widget.EditText']
   if len(edits)!=1:raise RuntimeError('composer not unique')
   entered=edits[0].attrib.get('text','')
  (DEV/('prompt-'+mode+'.txt')).write_text(entered,encoding='utf8')
  if entered.strip()!='C1_R2 '+mode:raise RuntimeError('exact prompt not present, no send')
  tap('发送')
 send_probe('abort')
 start=time.time();partial=False;i=0
 while time.time()-start<90:
  nodes=ui('await-partial-'+str(i));i+=1
  vals=[n.attrib.get('text','')+' '+n.attrib.get('content-desc','') for n in nodes]
  if any('partial-' in v for v in vals):partial=True;break
  time.sleep(.5)
 if not partial:raise RuntimeError('no partial visible; abort not sent')
 nodes=ui('before-abort')
 if not any('partial-' in n.attrib.get('text','')+' '+n.attrib.get('content-desc','') for n in nodes):raise RuntimeError('partial disappeared before abort')
 tap('停止生成')
 start=time.time();settled=False;i=0
 while time.time()-start<45:
  nodes=ui('abort-settle-'+str(i));i+=1
  if not any(n.attrib.get('content-desc')=='停止生成' and n.attrib.get('enabled')=='true' for n in nodes):settled=True;break
  time.sleep(1)
 if not settled:raise RuntimeError('abort did not settle')
 for i in range(4):
  ui('abort-review-'+str(i))
  guard();call(['shell','input','swipe','600','650','600','1200','450']);time.sleep(.4)
 tap('引擎');tap('停止引擎');waitlabel('启动引擎',120)
 tap('聊天');ui('chat-after-engine-stop')
 tap('引擎');tap('启动引擎');waitlabel('停止引擎',120)
 tap('聊天');ui('chat-after-restart')
 send_probe('success')
 start=time.time();found=False;i=0
 while time.time()-start<90:
  nodes=ui('recovery-response-'+str(i));i+=1
  vals=[n.attrib.get('text','')+' '+n.attrib.get('content-desc','') for n in nodes]
  if any('请求失败' in v for v in vals):raise RuntimeError('recovery request failed')
  if any('C1 final success' in v for v in vals):found=True;break
  time.sleep(.5)
 if not found:raise RuntimeError('recovery final missing')
 paths=text(['shell','run-as',PKG,'find','files/pihome/sessions','-type','f','-name','*.jsonl'],required=False).splitlines()
 paths=[p.strip() for p in paths if p.startswith('files/pihome/sessions/') and p.endswith('.jsonl') and '..' not in p]
 (DEV/'session-paths.json').write_text(json.dumps(paths,indent=2),encoding='utf8')
 for i,p in enumerate(paths):(DEV/('session-'+str(i)+'.jsonl')).write_text(ascat(p,required=False),encoding='utf8')
 (DEV/'abort-recovery.json').write_text(json.dumps({'partialObserved':partial,'abortSettled':settled,'normalStopRestart':True,'recoveryFinal':found,'apk':expected},indent=2),encoding='utf8')
 print('ABORT, NORMAL STOP/RESTART, RECOVERY: UI observed; inspect raw trace',flush=True)
"""
s=s[:start]+block+s[end:]
(out/'phone_c1_trace_abort.py').write_text(s,encoding='utf8')
n=(out/'phone_trace_notification.py').read_text(encoding='utf8').replace("'phone-c1-trace-success'","'phone-c1-trace-abort'")
(out/'phone_trace_abort_notification.py').write_text(n,encoding='utf8')
cl=(out/'cleanup_trace_device_temp.py').read_text(encoding='utf8').replace("'phone-c1-trace-success'","'phone-c1-trace-success','phone-c1-trace-abort'")
(out/'cleanup_trace_abort_temp.py').write_text(cl,encoding='utf8')
