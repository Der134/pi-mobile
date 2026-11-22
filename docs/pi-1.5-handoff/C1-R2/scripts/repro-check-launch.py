from run import *
d=ROOT/'repro-check';assert not d.exists();d.mkdir();shutil.copyfile(ROOT/'bootstrap-r2.py',d/'bootstrap-r2.py')
r=run('repro-bootstrap-r2',[sys.executable,'-X','utf8',str(d/'bootstrap-r2.py'),str(SHARED/'docs/pi-1.5-handoff/C1'),str(SHARED),str(OUT)],d,timeout=900);print(r);assert r['exitCode']==0
