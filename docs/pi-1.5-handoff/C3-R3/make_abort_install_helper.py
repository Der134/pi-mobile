import pathlib
out=pathlib.Path(__file__).parent
s=(out/'confirm_oppo_install.py').read_text(encoding='utf8').replace("'phone-c1-trace-error'","'phone-c1-trace-abort'")
(out/'confirm_abort_install.py').write_text(s,encoding='utf8')
