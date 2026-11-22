from run import *
d=ROOT/'repro-validation';d.mkdir();shutil.copyfile(ROOT/'bootstrap-r3.py',d/'bootstrap-r3.py')
r=run('fresh-bootstrap-r3',['python',str(d/'bootstrap-r3.py'),str(SHARED/'docs/pi-1.5-handoff/C1'),str(SHARED),str(SHARED/'docs/pi-1.5-handoff/C1-R2'),str(OUT)],d,timeout=1200);assert r['exitCode']==0
r=run('fresh-types-r3',['python',str(d/'rerun-types-r3.py')],d,timeout=1200);assert r['exitCode']==0
r=run('fresh-sdk-r3',['python',str(d/'launch.py'),'sdk-r3','types/sdk-r3-green.mts'],d,timeout=180);assert r['exitCode']==0
save('REPRO-VALIDATION.json',{'root':str(d),'bootstrap':0,'typesExpectedExits':[0,0,1,0,1],'sdk':0,'nodeIndex':digest(d/'types/node_modules/@types/node/index.d.ts'),'originalNodeIndex':digest(ROOT/'types/node_modules/@types/node/index.d.ts')})
