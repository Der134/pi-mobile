import pathlib
out=pathlib.Path(__file__).parent
s=(out/'tablet_probe.py').read_text(encoding='utf8').replace("DEV=OUT/'tablet-case'; DEV.mkdir(exist_ok=False)","DEV=OUT/'tablet-case-observed'; DEV.mkdir(exist_ok=False)")
(out/'tablet_probe_observed.py').write_text(s,encoding='utf8')
s=(out/'cleanup_tablet_temp.py').read_text(encoding='utf8').replace("'tablet-case'","'tablet-case-observed'")
(out/'cleanup_tablet_observed_temp.py').write_text(s,encoding='utf8')
