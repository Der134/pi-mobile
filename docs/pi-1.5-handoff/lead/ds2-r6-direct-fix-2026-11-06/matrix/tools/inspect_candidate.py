from pathlib import Path
p = Path('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work/lens-source/package/npm/node_modules/pi-lens/dist/index.js')
print('exists:', p.exists())
if p.exists():
    print('bytes:',p.stat().st_size)
    print(p.read_text(encoding='utf8')[-3000:])
root=Path('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work/lens-source/package')
for q in root.glob('*manifest*'):
    print(q, q.stat().st_size, q.read_text(encoding='utf8')[:500])
for pat in ['tools/node_modules/.bin/typescript-language-server','tools/node_modules/.bin/tsc','tools/node_modules/typescript-language-server/package.json','tools/node_modules/typescript/package.json']:
    q=root / pat
    print(q, q.exists(), q.stat().st_size if q.exists() else None)
import zipfile,json,hashlib
apk=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk')
with zipfile.ZipFile(apk) as z:
    for name in z.namelist():
        if 'lens' in name and ('manifest' in name or name.endswith('.tgz')):
            b=z.read(name)
            print('APK',name,len(b),hashlib.sha256(b).hexdigest())
            if 'manifest' in name:
                j=json.loads(b)
                print('version',j.get('version'),'files',len(j.get('files',{})))
                print('tools files',sum(k.startswith('tools/') for k in j['files']))
                for k,v in j.get('files',{}).items():
                    if k in ['tools/node_modules/.bin/typescript-language-server','tools/node_modules/.bin/tsc','tools/node_modules/typescript-language-server/package.json','tools/node_modules/typescript/package.json']:
                        print(k,v)
