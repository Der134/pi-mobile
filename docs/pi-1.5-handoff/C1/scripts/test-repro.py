from run import *
check=ROOT/'repro-check';check.mkdir();
for p in (OUT/'scripts').iterdir():
 if p.is_file():shutil.copyfile(p,check/p.name)
r=run('repro-bootstrap',[sys.executable,'-X','utf8',str(check/'bootstrap.py'),str(OUT),str(SHARED)],check,timeout=600);print(r)
if r['exitCode']==0:
 r=run('repro-q-litellm',[sys.executable,'-X','utf8',str(check/'launch.py'),'q-final-litellm','q-final-litellm.mjs'],check,timeout=180);print(r)
 r=run('repro-q-copilot',[sys.executable,'-X','utf8',str(check/'launch.py'),'q-final-copilot','q-final-copilot.mjs'],check,timeout=180);print(r)
 shutil.copytree(check/'delivery',OUT/'reproduction-check')
