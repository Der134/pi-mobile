from run import *
source=Path('C:/Users/12648/AppData/Local/Temp/pi-w1-2026-11-04/agent/npm')
dest=ROOT/'runtime/agent/npm'
assert source.is_dir()
r=run('copy-w1-npm',['robocopy',str(source),str(dest),'/E','/XJ','/XF','auth.json','/NFL','/NDL','/NJH','/NJS'],ROOT,timeout=600)
assert r['exitCode']<8
rows=[]
for p in source.rglob('*'):
 if p.is_file() and p.name.lower()!='auth.json':
  q=dest/p.relative_to(source); a=digest(p);b=digest(q);assert a==b;rows.append({'path':p.relative_to(source).as_posix(),'sha256':a})
save('w1-dependencies.json',rows)
shutil.copyfile(SHARED/'docs/pi-1.5-handoff/lead/W4-followup/device-fixtures/probe-faux.ts',ROOT/'runtime/agent/probe-faux.ts')
(ROOT/'runtime/agent/extensions').mkdir(exist_ok=True)
shutil.copyfile(ROOT/'runtime/agent/probe-faux.ts',ROOT/'runtime/agent/extensions/probe-faux.ts')
print(len(rows))
