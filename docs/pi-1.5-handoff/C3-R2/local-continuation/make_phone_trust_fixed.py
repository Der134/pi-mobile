import pathlib
out=pathlib.Path(__file__).parent
s=(out/'phone_probe_followup.py').read_text(encoding='utf8')
s=s.replace("DEV=OUT/'phone-case-followup'; DEV.mkdir(exist_ok=False)","DEV=OUT/'phone-case-trust-fixed'; DEV.mkdir(exist_ok=False)")
old="  if any(n.attrib.get('content-desc')==label and n.attrib.get('enabled')=='true' for n in nodes):return\n  time.sleep(5)"
new="""  if any(n.attrib.get('content-desc')=='是我放的，继续' and n.attrib.get('clickable')=='true' for n in nodes):
   tap('是我放的，继续')
   continue
  if any(n.attrib.get('content-desc')==label and n.attrib.get('enabled')=='true' for n in nodes):return
  time.sleep(5)"""
if old not in s:raise RuntimeError('expected wait block missing')
s=s.replace(old,new)
(out/'phone_probe_trust_fixed.py').write_text(s,encoding='utf8')
n=(out/'handle_debug_notification.py').read_text(encoding='utf8').replace("'phone-case-followup'","'phone-case-trust-fixed'")
(out/'handle_trust_debug_notification.py').write_text(n,encoding='utf8')
cl=(out/'cleanup_followup_temp.py').read_text(encoding='utf8').replace("'phone-case-followup'","'phone-case-trust-fixed'")
(out/'cleanup_trust_temp.py').write_text(cl,encoding='utf8')
v=(out/'verify_phone_followup_after.py').read_text(encoding='utf8').replace("'phone-case-followup'","'phone-case-trust-fixed'")
(out/'verify_phone_trust_after.py').write_text(v,encoding='utf8')
