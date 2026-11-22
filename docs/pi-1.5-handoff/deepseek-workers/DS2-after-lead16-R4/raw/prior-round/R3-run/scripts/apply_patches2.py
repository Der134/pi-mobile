import hashlib, json, tarfile
from pathlib import Path
WS=Path(r'D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd')
LENS=WS/'work'/'lens-tree'/'package'
SRC=WS/'work'/'source'
EV=WS/'evidence'
def sha(b): return hashlib.sha256(b).hexdigest()
def sha_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
res={}
# A. normalise patched dist to LF and rebuild asset
dist = LENS/'npm'/'node_modules'/'pi-lens'/'dist'/'index.js'
raw = dist.read_bytes(); lf = raw.replace(b'\r\n', b'\n'); dist.write_bytes(lf)
out = WS/'work'/'lens-assets-r3.tgz'
members=[(p.relative_to(LENS).as_posix(),p) for p in sorted(LENS.rglob('*')) if p.is_file()]
with tarfile.open(out,'w:gz',format=tarfile.GNU_FORMAT) as t:
    for rel,p in members:
        ti=tarfile.TarInfo(rel); ti.size=p.stat().st_size; ti.mtime=0; ti.mode=0o644; ti.uid=ti.gid=0; ti.uname=ti.gname=''
        with open(p,'rb') as fh: t.addfile(ti,fh)
man = json.loads((SRC/'app'/'assets'/'engine'/'lens-assets-manifest.json').read_text(encoding='utf-8'))
man['archiveSha256']=sha_file(out); man['version']=3
man['files']['npm/node_modules/pi-lens/dist/index.js']=sha(lf)
manp = WS/'work'/'lens-assets-manifest-r3.json'
manp.write_text(json.dumps(man,separators=(',',':'),ensure_ascii=False),encoding='utf-8')
(SRC/'app'/'assets'/'engine'/'lens-assets.tgz').write_bytes(out.read_bytes())
(SRC/'app'/'assets'/'engine'/'lens-assets-manifest.json').write_bytes(manp.read_bytes())
res['asset']={'tgzSha256':sha_file(out),'tgzBytes':out.stat().st_size,'members':len(members),'manifestSha256':sha_file(manp),'version':3}
# B. lens_assets.dart tools symlinks
la = SRC/'app'/'lib'/'lens_assets.dart'; lat = la.read_text(encoding='utf-8')
anchor = '    return LensRuntime(dest.path, bin.path);'; assert lat.count(anchor)==1, 'lens anchor'
ins = (WS/'work'/'ins-lens-tools.dart').read_text(encoding='utf-8')
lat2 = lat.replace(anchor, ins); la.write_bytes(lat2.encode())
res['lensAssets']={'beforeSha256':sha(lat.encode()),'afterSha256':sha(lat2.encode())}
# C. engine_service.dart heap helper + engine-only injection
es = SRC/'app'/'lib'/'engine_service.dart'; est = es.read_text(encoding='utf-8')
a2 = '  static const _npmTgzAsset'; assert est.count(a2)==1, 'heap anchor'
helper = (WS/'work'/'ins-heap.dart').read_text(encoding='utf-8')
est2 = est.replace(a2, helper)
rpc_anchor = "'BASH_ENV': bashEnv,"; assert est2.count(rpc_anchor)==1, 'rpc anchor'
est2 = est2.replace(rpc_anchor, rpc_anchor + "\n          if (engineNodeHeapOption() != null) 'NODE_OPTIONS': engineNodeHeapOption()!,")
dollar = chr(36)
cli_anchor = "'BASH_ENV': '" + dollar + "supportPath/bash_env.sh',"
res['cliAnchorCount']=est2.count(cli_anchor)
if est2.count(cli_anchor)==1:
    est2 = est2.replace(cli_anchor, cli_anchor + "\n        if (engineNodeHeapOption() != null) 'NODE_OPTIONS': engineNodeHeapOption()!,")
es.write_bytes(est2.encode())
res['engineService']={'beforeSha256':sha(est.encode()),'afterSha256':sha(est2.encode()),'cliInjected':est2.count(cli_anchor)>0}
(EV/'app-patches-r3.json').write_text(json.dumps(res,indent=2),encoding='utf-8')
print(json.dumps(res, indent=1))