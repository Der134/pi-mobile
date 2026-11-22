import pathlib
out=pathlib.Path(__file__).parent
src=(out/'phone_probe_attempt3.py').read_text(encoding='utf8')
src=src.replace("DEV=OUT/'phone-case-3'; DEV.mkdir(exist_ok=False)","DEV=OUT/'phone-case-diagnostic'; DEV.mkdir(exist_ok=False)")
src=src.replace("WORK=pathlib.Path((OUT/'temp-path.txt').read_text().strip())","import tempfile\nWORK=pathlib.Path(tempfile.mkdtemp(prefix='pipocket-C3-device-diagnostic-'))")
needle="except Exception:\n failed=True\n (DEV/'failure.txt').write_text"
replacement="""except Exception:
 failed=True
 # Collect only logs from this newly installed isolated debug app, never user auth.
 if installed:
  try:
   names=text(['shell','run-as',PKG,'ls','files/logs'],required=False).splitlines()
   for name in names:
    if re.fullmatch(r'engine-\\d{4}-\\d{2}-\\d{2}\\.log',name):
     raw=ascat('files/logs/'+name,required=False)
     (DEV/name).write_text(raw,encoding='utf8')
   raw=ascat('files/probe-c3-faux-processes.jsonl',required=False)
   (DEV/'faux-processes-on-failure.jsonl').write_text(raw,encoding='utf8')
   (DEV/'debug-pid-on-failure.txt').write_text(text(['shell','pidof',PKG],required=False),encoding='utf8')
  except Exception as collect_error:
   (DEV/'diagnostic-error.txt').write_text(repr(collect_error),encoding='utf8')
 (DEV/'failure.txt').write_text"""
if needle not in src:raise SystemExit('expected handler not found')
src=src.replace(needle,replacement)
src=src.replace("print('phone probe finished; inspect failure and cleanup evidence',flush=True)","(DEV/'temporary-path.txt').write_text(str(WORK),encoding='utf8')\n print('phone probe finished; inspect failure and cleanup evidence',flush=True)")
(out/'phone_probe_diagnostic.py').write_text(src,encoding='utf8')
print('generated; new output directory; captures debug-only logs before uninstall')
