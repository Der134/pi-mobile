import pathlib
out=pathlib.Path(__file__).parent
p=out/'phone_c1_trace_error.py';s=p.read_text(encoding='utf8')
needle=" tap('发送')\n start=time.time();found=False;i=0"
replacement=""" tap('发送')
 for frame in range(12):
  snap('partial-frame-'+str(frame))
  time.sleep(.35)
 start=time.time();found=False;i=0"""
if needle not in s:raise RuntimeError('send anchor')
s=s.replace(needle,replacement)
needle2="json.dumps({'focus':focus,'width':w,'height':h,'nonwhite':nonwhite},ensure_ascii=False,indent=2)"
rep2="json.dumps({'focus':focus,'width':w,'height':h,'nonwhite':nonwhite,'host_unix_time':time.time()},ensure_ascii=False,indent=2)"
if needle2 not in s:raise RuntimeError('screenshot metadata anchor')
s=s.replace(needle2,rep2)
(out/'phone_c1_trace_error_snap.py').write_text(s,encoding='utf8')
