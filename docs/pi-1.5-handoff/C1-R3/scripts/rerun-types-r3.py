from run import *
checks=[]
for name,expected in [('expanded-r3',0),('host-six-r3',0),('sdk-r3-red',1),('sdk-r3-green',0),('sdk-negative',1)]:
 r=run('repro-types-'+name,[shutil.which('node'),str(ROOT/'types/node_modules/typescript/bin/tsc'),'-p','tsconfig-'+name+'.json','--pretty','false'],ROOT/'types',timeout=180);checks.append(r);assert r['exitCode']==expected,name
 if name=='sdk-r3-red':assert 'TS2322' in (OUT/'logs'/('repro-types-'+name+'.stdout')).read_text()
 if name=='sdk-negative':assert 'TS2305' in (OUT/'logs'/('repro-types-'+name+'.stdout')).read_text()
save('TYPES-RERUN.json',checks)
