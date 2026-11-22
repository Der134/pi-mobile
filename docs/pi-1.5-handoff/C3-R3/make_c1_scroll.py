import pathlib
out=pathlib.Path(__file__).parent
s=(out/'phone_c1_success.py').read_text(encoding='utf8').replace("DEV=OUT/'phone-c1-success'; DEV.mkdir(exist_ok=False)","DEV=OUT/'phone-c1-scroll'; DEV.mkdir(exist_ok=False)")
start=s.index('def disable_setting(fragment):');end=s.index('\ndef main():',start)
replacement="""def disable_setting(fragment):
 for i in range(20):
  tag='scroll-'+fragment+'-'+str(i)
  nodes=ui(tag)
  switches=[n for n in nodes if n.attrib.get('class')=='android.widget.Switch' and fragment in n.attrib.get('content-desc','')]
  if len(switches)==1:
   switch=switches[0];state=switch.attrib.get('checked')
   if state not in ('true','false'):raise RuntimeError('unknown switch state '+fragment)
   if state=='true':
    # Another complete dump immediately before the click.
    nodes=ui(tag+'-before-click')
    switches=[n for n in nodes if n.attrib.get('class')=='android.widget.Switch' and fragment in n.attrib.get('content-desc','') and n.attrib.get('clickable')=='true']
    if len(switches)!=1 or switches[0].attrib.get('checked')!='true':raise RuntimeError('switch changed')
    nums=list(map(int,re.findall(r'\\\\d+',switches[0].attrib['bounds'])))
    guard();call(['shell','input','tap',(nums[0]+nums[2])//2,(nums[1]+nums[3])//2]);time.sleep(1)
   nodes=ui(tag+'-after')
   matches=[n for n in nodes if n.attrib.get('class')=='android.widget.Switch' and fragment in n.attrib.get('content-desc','')]
   if len(matches)!=1 or matches[0].attrib.get('checked')!='false':raise RuntimeError('switch did not turn off '+fragment)
   return
  if len(switches)>1:raise RuntimeError('ambiguous switch '+fragment)
  guard();call(['shell','input','swipe','900','2440','900','1080','500']);time.sleep(.5)
 raise RuntimeError('switch not found by scrolling '+fragment)
"""
s=s[:start]+replacement+s[end:]
s=s.replace("tap('设置');tap('压缩与重试')","tap('设置')")
(out/'phone_c1_scroll.py').write_text(s,encoding='utf8')
notify=(out/'phone_notification.py').read_text(encoding='utf8').replace("'phone-c1-success'","'phone-c1-scroll'")
(out/'phone_scroll_notification.py').write_text(notify,encoding='utf8')
print('generated scroll version')
