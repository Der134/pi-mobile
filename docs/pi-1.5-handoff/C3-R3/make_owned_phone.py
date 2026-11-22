import pathlib
out=pathlib.Path(__file__).parent
s=(out/'phone_c1_scroll.py').read_text(encoding='utf8').replace("'phone-c1-scroll'","'phone-c1-owned'")
(out/'phone_c1_owned.py').write_text(s,encoding='utf8')
s=(out/'phone_scroll_notification.py').read_text(encoding='utf8').replace("'phone-c1-scroll'","'phone-c1-owned'")
(out/'phone_owned_notification.py').write_text(s,encoding='utf8')
s=(out/'cleanup_device_temp.py').read_text(encoding='utf8').replace("'phone-c1-success','phone-c1-scroll'","'phone-c1-success','phone-c1-scroll','phone-c1-owned'")
(out/'cleanup_owned_device_temp.py').write_text(s,encoding='utf8')
