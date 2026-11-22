import hashlib, io, json, os, tarfile
from pathlib import Path
WS=Path(r'D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd')
LENS=WS/'work'/'lens-tree'/'package'
ENG=WS/'work'/'source'/'app'/'assets'/'engine'
EV=WS/'evidence'
def sha(b): return hashlib.sha256(b).hexdigest()
def sha_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
res={}
# 1. rebuild lens tgz deterministically from lens tree
out = WS/'work'/'lens-assets-r3.tgz'
members=[]
for p in sorted(LENS.rglob('*')):
    rel = p.relative_to(LENS).as_posix()
    if p.is_file(): members.append((rel,p))
with tarfile.open(out,'w:gz',format=tarfile.GNU_FORMAT) as t:
    for rel,p in members:
        ti = tarfile.TarInfo(rel)
        ti.size = p.stat().st_size; ti.mtime = 0; ti.mode = 0o644; ti.uid=ti.gid=0; ti.uname=ti.gname=''
        with open(p,'rb') as fh: t.addfile(ti, fh)
res['tgz']={'path':str(out),'bytes':out.stat().st_size,'sha256':sha_file(out),'members':len(members)}
# 2. update manifest
man = json.loads((ENG/'lens-assets-manifest.json').read_text(encoding='utf-8'))
oldMan = dict(man)
man['archiveSha256']=res['tgz']['sha256']
man['version']=int(man.get('version',2))+1
man['files']['npm/node_modules/pi-lens/dist/index.js']=sha((LENS/'npm'/'node_modules'/'pi-lens'/'dist'/'index.js').read_bytes())
(WS/'work'/'lens-assets-manifest-r3.json').write_text(json.dumps(man,separators=(',',':'),ensure_ascii=False),encoding='utf-8')
res['manifest']={'versionOld':oldMan.get('version'),'versionNew':man['version'],'filesOld':len(oldMan['files']),'filesNew':len(man['files']),'sha256':sha_file(WS/'work'/'lens-assets-manifest-r3.json'),'bytes':(WS/'work'/'lens-assets-manifest-r3.json').stat().st_size}
# 3. syntax check patched dist via node --check on mjs copy
mjs = WS/'work'/'dist-check.mjs'
mjs.write_bytes((LENS/'npm'/'node_modules'/'pi-lens'/'dist'/'index.js').read_bytes())
res['dist']={'checkPath':str(mjs),'sha256':sha_file(mjs)}
(EV/'lens-asset-r3.json').write_text(json.dumps(res,indent=2),encoding='utf-8')
print(json.dumps(res, indent=1))