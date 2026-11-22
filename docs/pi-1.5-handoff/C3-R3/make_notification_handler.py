import pathlib
out=pathlib.Path(__file__).parent
s=(out.parent/'C3-R2/local-continuation/handle_debug_notification.py').read_text(encoding='utf8')
s=s.replace("pathlib.Path(__file__).parent/'phone-case-followup'","pathlib.Path(__file__).parent/'phone-c1-success'")
(out/'phone_notification.py').write_text(s,encoding='utf8')
