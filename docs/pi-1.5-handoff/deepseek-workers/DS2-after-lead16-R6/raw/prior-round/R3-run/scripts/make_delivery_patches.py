import difflib, hashlib, io, json, shutil, tarfile, zipfile
from pathlib import Path
WS=Path(r'D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd'); DL=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R3')
R2=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R2')
SRC=WS/'work'/'source'; LENS=WS/'work'/'lens-tree'/'package'; ORIG=WS/'work'/'orig'
def sha(b): return hashlib.sha256(b).hexdigest()
def sha_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
res={'diffs':{},'noticeAsset':{}}
# 1. pristine originals from candidate-source.zip
ORIG.mkdir(parents=True, exist_ok=True)
z=zipfile.ZipFile('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
for rel,dest in [('app/lib/lens_assets.dart','lens_assets.dart'),('app/lib/engine_service.dart','engine_service.dart'),('app/assets/engine/lens-assets.tgz','lens-assets-orig.tgz')]:
    (ORIG/dest).write_bytes(z.read(rel))
z.close()
# 2. diffs
pairs=[('lens_assets.dart','app/lib/lens_assets.dart','0001-app-lens_assets-tools-symlinks.patch'),
       ('engine_service.dart','app/lib/engine_service.dart','0002-app-engine_service-heap.patch')]
for orig,cur,outname in pairs:
    a=(ORIG/orig).read_text(encoding='utf-8').splitlines(True)
    b=(SRC/cur).read_text(encoding='utf-8').splitlines(True)
    d=''.join(difflib.unified_diff(a,b,fromfile='a/'+cur,tofile='b/'+cur,n=4))
    (DL/'patches'/outname).write_text(d,encoding='utf-8')
    res['diffs'][outname]={'lines':d.count(chr(10)),'bytes':len(d.encode()),'sha256':sha(d.encode())}
# 3. pi-lens dist diff (from original tgz)
with tarfile.open(ORIG/'lens-assets-orig.tgz','r:gz') as t:
    od=t.extractfile('package/npm/node_modules/pi-lens/dist/index.js').read()
nd=(LENS/'npm'/'node_modules'/'pi-lens'/'dist'/'index.js').read_bytes()
d3=''.join(difflib.unified_diff(od.decode('utf-8').splitlines(True), nd.decode('utf-8').splitlines(True), fromfile='a/npm/node_modules/pi-lens/dist/index.js', tofile='b/npm/node_modules/pi-lens/dist/index.js', n=4))
(DL/'patches'/'0003-lens-dist-managed-tools-path.patch').write_text(d3,encoding='utf-8')
res['diffs']['0003-lens-dist-managed-tools-path.patch']={'lines':d3.count(chr(10)),'bytes':len(d3.encode()),'sha256':sha(d3.encode()),'origSha256':sha(od),'newSha256':sha(nd)}
# 4. notice addendum candidate: copy 13 notice texts into lens tree + rebuild tgz/manifest
notices_src=R2/'docs'/'notices'
gm=json.loads((R2/'checks'/'GRAMMAR-MAPPING-R2.json').read_text(encoding='utf-8'))
dist_notices=LENS/'notices'; dist_notices.mkdir(parents=True, exist_ok=True)
added=[]
for row in gm['files']:
    if row.get('shippedNotice'): continue
    src=row['source']; name=row['distPath'].split('/')[-1]
    if src.get('package'):
        key=src['package']+'@'+str(src.get('version'))
        cand=[p for p in notices_src.glob(key+'-*')]
    else:
        cand=[p for p in notices_src.glob('cue@*-LICENSE')]
    if not cand:
        added.append({'wasm':name,'status':'NOTICE_TEXT_MISSING'}); continue
    tgt=dist_notices/(name+'.LICENSE')
    shutil.copyfile(cand[0], tgt)
    added.append({'wasm':name,'noticeFile':name+'.LICENSE','bytes':tgt.stat().st_size,'sha256':sha_file(tgt),'sourceFile':cand[0].name})
res['noticeAsset']['added']=added
out=WS/'work'/'lens-assets-r3-notice.tgz'
members=[(p.relative_to(LENS).as_posix(),p) for p in sorted(LENS.rglob('*')) if p.is_file()]
with tarfile.open(out,'w:gz',format=tarfile.GNU_FORMAT) as t:
    for rel,p in members:
        ti=tarfile.TarInfo(rel); ti.size=p.stat().st_size; ti.mtime=0; ti.mode=0o644; ti.uid=ti.gid=0; ti.uname=ti.gname=''
        with open(p,'rb') as fh: t.addfile(ti,fh)
man=json.loads((SRC/'app'/'assets'/'engine'/'lens-assets-manifest.json').read_text(encoding='utf-8'))
man['archiveSha256']=sha_file(out)
for a in added:
    if 'sha256' in a: man['files']['notices/'+a['noticeFile']]=a['sha256']
manp=WS/'work'/'lens-assets-manifest-r3-notice.json'
manp.write_text(json.dumps(man,separators=(',',':'),ensure_ascii=False),encoding='utf-8')
shutil.copyfile(out, DL/'patches'/'lens-assets-r3-with-notices.tgz')
shutil.copyfile(manp, DL/'patches'/'lens-assets-manifest-r3-with-notices.json')
res['noticeAsset'].update({'tgzSha256':sha_file(out),'tgzBytes':out.stat().st_size,'members':len(members),'manifestSha256':sha_file(manp),'files':len(man['files'])})
(WS/'evidence'/'patches-r3.json').write_text(json.dumps(res,indent=2),encoding='utf-8')
print(json.dumps(res, indent=1)[:2500])