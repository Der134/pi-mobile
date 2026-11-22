from run import *
from PIL import Image
checks=[]
for p in (OUT/'i').glob('*.output.*'):
 with Image.open(p) as im:im.load();checks.append({'path':p.relative_to(OUT).as_posix(),'format':im.format,'mode':im.mode,'size':list(im.size),'sha256':digest(p)})
save('i/independent-decode.json',checks)
inputs=json.loads((OUT/'INPUTS.json').read_text());delta=[]
for row in inputs:
 p=SHARED/row['path'];actual=digest(p) if p.is_file() else None
 if actual!=row['sha256']:delta.append({'path':row['path'],'before':row['sha256'],'after':actual})
save('input-drift.json',{'checked':len(inputs),'changes':delta,'attribution':'No process audit; no writer attribution made'})
tracked=json.loads((OUT/'tracked-source.json').read_text());save('shared-tracked-end-verification.json',[{'path':r['path'],'beforeSha256':r['sha256'],'afterSha256':digest(SHARED/'pipocket'/r['path']),'match':r['sha256']==digest(SHARED/'pipocket'/r['path'])} for r in tracked]);snapshot('end-before-delivery')
a=['D:/Android/sdk/platform-tools/adb.exe','-s','emulator-5594'];r=run('own-emulator-name',a+['emu','avd','name'],ROOT);assert r['exitCode']==0;assert 'c1_protocol_20261105' in (OUT/'logs/own-emulator-name.stdout').read_text()
r=run('own-emulator-screen',a+['exec-out','screencap','-p'],ROOT);assert r['exitCode']==0
with Image.open(OUT/'logs/own-emulator-screen.stdout') as im:save('android-screen-metadata.json',{'size':list(im.size),'format':im.format,'note':'Stock launcher only; no PiPocket package installed or validated'})
print(run('own-emulator-stop',a+['emu','kill'],ROOT));print('input changes',delta)
