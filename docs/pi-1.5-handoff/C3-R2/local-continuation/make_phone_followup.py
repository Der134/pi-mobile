import pathlib,shutil,json
out=pathlib.Path(__file__).parent
src=out/'device-fixtures';dst=out/'device-fixtures-followup'
if dst.exists():raise SystemExit('fixture directory exists')
shutil.copytree(src,dst)
script=json.loads((dst/'probe-c3-script.json').read_text(encoding='utf8'))
if len(script)!=2 or script[1].get('text')!='parent done':raise RuntimeError('unexpected old faux script')
script.append({'text':'background acknowledged'})
(dst/'probe-c3-script.json').write_text(json.dumps(script,ensure_ascii=False,indent=2),encoding='utf8')
s=(out/'phone_probe_ime_fixed.py').read_text(encoding='utf8')
s=s.replace("DEV=OUT/'phone-case-ime-fixed'; DEV.mkdir(exist_ok=False)","DEV=OUT/'phone-case-followup'; DEV.mkdir(exist_ok=False)")
s=s.replace("fixture=OUT/'device-fixtures'","fixture=OUT/'device-fixtures-followup'")
old=" nodes=ui('complete-chat')\n team=[n for n in nodes"
new=""" started=time.time();ack=False
 while time.time()-started<45:
  nodes=ui('complete-chat-'+str(int(time.time()-started)))
  vals=[n.attrib.get('text','')+' '+n.attrib.get('content-desc','') for n in nodes]
  if any('No more faux responses queued' in v or '请求失败' in v for v in vals):
   raise RuntimeError('parent UI reports failed request')
  if any('background acknowledged' in v for v in vals):ack=True;break
  time.sleep(2)
 if not ack:raise RuntimeError('parent acknowledgement not observed')
 nodes=ui('complete-chat')
 team=[n for n in nodes"""
if old not in s:raise RuntimeError('expected completion point missing')
s=s.replace(old,new)
(out/'phone_probe_followup.py').write_text(s,encoding='utf8')
print('fixture and separate diagnostic runner created')
