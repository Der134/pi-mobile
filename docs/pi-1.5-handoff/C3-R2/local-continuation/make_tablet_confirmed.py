import pathlib
out=pathlib.Path(__file__).parent
for source,dest in [('tablet_probe.py','tablet_probe_confirmed.py'),('cleanup_tablet_temp.py','cleanup_tablet_confirmed_temp.py')]:
 s=(out/source).read_text(encoding='utf8').replace("'tablet-case'","'tablet-case-confirmed'")
 (out/dest).write_text(s,encoding='utf8')
s=(out/'confirm_tablet_install.py').read_text(encoding='utf8').replace("'tablet-install-observation'","'tablet-install-confirmed'")
(out/'confirm_tablet_install_current.py').write_text(s,encoding='utf8')
