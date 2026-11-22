import pathlib
p=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3-R2\local-continuation')
s=(p/'phone_probe_attempt1.py').read_text(encoding='utf8')
s=s.replace("DEV=OUT/'phone-case'; DEV.mkdir(exist_ok=False)","DEV=OUT/'phone-case-retry'; DEV.mkdir(exist_ok=False)")
old="""def guard():
 f=current()
 if PKG not in f:raise RuntimeError('foreground is not debug app: '+f)
 return f
"""
new="""def guard():
 f=current()
 if 'com.android.permissioncontroller' in f:
  data=call(['exec-out','screencap','-p']).stdout
  image=Image.open(io.BytesIO(data))
  if image.size not in [(1440,3168),(3168,1440)]:raise RuntimeError('permission screen dimensions')
  (DEV/'system-permission.png').write_bytes(data)
  rem='/data/local/tmp/'+NAME+'-permission.xml'
  try:
   call(['shell','uiautomator','dump',rem],timeout=60)
   raw=call(['exec-out','cat',rem]).stdout
  finally:call(['shell','rm','-f',rem],required=False)
  (DEV/'system-permission.xml').write_bytes(raw)
  print('WAITING_FOR_SYSTEM_PERMISSION',flush=True)
  start=time.time()
  while time.time()-start<300:
   time.sleep(2);f=current()
   if PKG in f:
    print('SYSTEM_PERMISSION_DISMISSED',flush=True)
    return f
   if 'com.android.permissioncontroller' not in f:raise RuntimeError('unexpected foreground while waiting: '+f)
  raise RuntimeError('system permission remained pending after 300 seconds')
 if PKG not in f:raise RuntimeError('foreground is not debug app: '+f)
 return f
"""
assert s.count(old)==1
s=s.replace(old,new)
s=s.replace('try:\n main()\nexcept Exception:\n','failed=False\ntry:\n main()\nexcept Exception:\n failed=True\n')
s += "\nif failed: sys.exit(1)\n"
(p/'phone_probe_retry.py').write_text(s,encoding='utf8')
print('retry script prepared')
