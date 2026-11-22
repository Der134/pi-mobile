import pathlib
out=pathlib.Path(__file__).parent
s=(out/'phone_probe_trust_fixed.py').read_text(encoding='utf8')
s=s.replace("DEV=OUT/'phone-case-trust-fixed'; DEV.mkdir(exist_ok=False)","DEV=OUT/'tablet-case'; DEV.mkdir(exist_ok=False)")
s=s.replace("SERIAL='3B1647011PA00000'","SERIAL='02888C1205441540'")
s=s.replace("[(1440,3168),(3168,1440)]","[(2136,3200),(3200,2136)]")
s=s.replace("if p.returncode or b'Success' not in p.stdout:raise RuntimeError('debug install failed; see install.txt')", """if p.returncode or b'Success' not in p.stdout:
  f=current();(DEV/'install-failure-focus.txt').write_text(f,encoding='utf8')
  if any(x in f.lower() for x in ('installer','security','permissioncontroller')):
   (DEV/'install-failure-screen.png').write_bytes(call(['exec-out','screencap','-p'],required=False).stdout)
   remote_path='/data/local/tmp/'+NAME+'-installer.xml'
   try:
    call(['shell','uiautomator','dump',remote_path],required=False,timeout=60)
    (DEV/'install-failure-ui.xml').write_bytes(call(['exec-out','cat',remote_path],required=False).stdout)
   finally:call(['shell','rm','-f',remote_path],required=False)
  raise RuntimeError('debug install failed; see install.txt and captured focus')""")
(out/'tablet_probe.py').write_text(s,encoding='utf8')
n=(out/'handle_debug_notification.py').read_text(encoding='utf8').replace("'phone-case-followup'","'tablet-case'").replace("'3B1647011PA00000'","'02888C1205441540'").replace("!=(1440,3168)","not in ((2136,3200),(3200,2136))").replace("'size':[1440,3168]","'size':list(Image.open(io.BytesIO(img)).size)")
(out/'tablet_notification.py').write_text(n,encoding='utf8')
cl=(out/'cleanup_followup_temp.py').read_text(encoding='utf8').replace("'phone-case-followup'","'tablet-case'")
(out/'cleanup_tablet_temp.py').write_text(cl,encoding='utf8')
v=(out/'verify_phone_trust_after.py').read_text(encoding='utf8').replace("'phone-case-trust-fixed'","'tablet-case'").replace("'3B1647011PA00000'","'02888C1205441540'")
(out/'verify_tablet_after.py').write_text(v,encoding='utf8')
