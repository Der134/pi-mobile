import pathlib
out=pathlib.Path(__file__).parent
s=(out/'phone_c1_owned.py').read_text(encoding='utf8').replace("'phone-c1-owned'","'phone-c1-manual'")
start=s.index(" tap('',cls='android.widget.EditText')\n guard();call(['shell','input','text','C1_R2%ssuccess'])")
end=s.index(" tap('发送')",start)
replacement=""" tap('',cls='android.widget.EditText')
 print('WAITING_FOR_MANUAL_PROBE: C1_R2 success; do not send',flush=True)
 started=time.time();entered='';i=0
 while time.time()-started<240:
  nodes=ui('manual-input-'+str(i));i+=1
  edits=[n for n in nodes if n.attrib.get('class')=='android.widget.EditText']
  if len(edits)!=1:raise RuntimeError('composer not unique')
  entered=edits[0].attrib.get('text','')
  if entered.strip()=='C1_R2 success':break
  time.sleep(3)
 (DEV/'prompt-observed.txt').write_text(entered,encoding='utf8')
 if entered.strip()!='C1_R2 success':raise RuntimeError('manual probe was not entered; nothing sent')
"""
s=s[:start]+replacement+s[end:]
(out/'phone_c1_manual.py').write_text(s,encoding='utf8')
n=(out/'phone_owned_notification.py').read_text(encoding='utf8').replace("'phone-c1-owned'","'phone-c1-manual'")
(out/'phone_manual_notification.py').write_text(n,encoding='utf8')
cl=(out/'cleanup_owned_device_temp.py').read_text(encoding='utf8').replace("'phone-c1-owned'","'phone-c1-owned','phone-c1-manual'")
(out/'cleanup_manual_temp.py').write_text(cl,encoding='utf8')
