import pathlib,shutil,json,hashlib
out=pathlib.Path(__file__).parent
src=out/'c1-device-fixture';dst=out/'c1-device-fixture-slow'
dst.mkdir(exist_ok=False)
for p in src.iterdir():shutil.copyfile(p,dst/p.name)
extension=dst/'probe-c1-r2.ts'
s=extension.read_text(encoding='utf8')
old='{A:350,B:550,C:750}';new='{A:1200,B:1600,C:2000}'
if s.count(old)!=1:raise RuntimeError('delay anchor')
extension.write_text(s.replace(old,new),encoding='utf8')
(out/'c1-device-slow-hashes.json').write_text(json.dumps([{'path':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(dst.iterdir())],indent=2),encoding='utf8')
s=(out/'final-ui/phone_c1_final_success.py').read_text(encoding='utf8')
s=s.replace("OUT=pathlib.Path(__file__).resolve().parent","OUT=pathlib.Path(__file__).resolve().parent")
s=s.replace("'pipocket-C3-R3-final-debug.apk'","'pipocket-C3-R3-trace-debug.apk'")
s=s.replace("'phone-c1-final-success'","'phone-c1-trace-success'")
s=s.replace("(OUT/'apk-binding.json')","(OUT/'trace-apk-binding.json')")
s=s.replace("OUT.parent/'c1-device-fixture","OUT/'c1-device-fixture-slow")
needle=" if installed:\n  try:\n   for n in text(['shell','run-as',PKG,'ls','files/logs'],required=False).splitlines():"
replacement=""" if installed:
  try:
   raw=call(['exec-out','run-as',PKG,'cat','files/probe-c3-r3-rpc.jsonl'],required=False).stdout
   (DEV/'engine-rpc-trace.jsonl').write_bytes(raw)
  except Exception as e:(DEV/'trace-read-error.txt').write_text(repr(e),encoding='utf8')
  try:
   for n in text(['shell','run-as',PKG,'ls','files/logs'],required=False).splitlines():"""
if needle not in s:raise RuntimeError('cleanup anchor')
s=s.replace(needle,replacement)
(out/'phone_c1_trace_success.py').write_text(s,encoding='utf8')
n=(out/'phone_owned_notification.py').read_text(encoding='utf8').replace("'phone-c1-owned'","'phone-c1-trace-success'")
(out/'phone_trace_notification.py').write_text(n,encoding='utf8')
cl=(out/'cleanup_owned_device_temp.py').read_text(encoding='utf8').replace("'phone-c1-owned'","'phone-c1-owned','phone-c1-trace-success'").replace("'pipocket-C3-R3-debug.apk'","'pipocket-C3-R3-trace-debug.apk'").replace("'apk-binding.json'","'trace-apk-binding.json'")
(out/'cleanup_trace_device_temp.py').write_text(cl,encoding='utf8')
