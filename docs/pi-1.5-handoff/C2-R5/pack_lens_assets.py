import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile

out=Path(__file__).resolve().parent
hand=out.parent
fixed=hand/'C3/fixed-npm.tgz'
offline=hand/'lead/C2-R3-review/offline-lsp'
packages=json.loads((offline/'PACKAGES.json').read_text(encoding='utf-8'))
graph=json.loads((out/'lens-lock-graph.json').read_text(encoding='utf-8'))
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
if digest(fixed)!='44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5': raise RuntimeError('fixed npm hash mismatch')
for item in packages:
    if digest(offline/item['file'])!=item['sha256']: raise RuntimeError('LSP archive mismatch')
rows=[]
with tempfile.TemporaryDirectory(prefix='pipocket-c2-r5-pack-') as tmp:
    root=Path(tmp)
    with tarfile.open(fixed,'r:gz') as t: t.extractall(root/'fixed',filter='data')
    npm=root/'fixed/npm'
    lens=npm/'node_modules/pi-lens'
    if digest(lens/'dist/index.js')!='59e40189c1b4c00b5bd928ee93f474762b9df8530debca90eb363d5ab2c1749c': raise RuntimeError('lens input mismatch')
    patches=[hand/'C2-R4/resume-20261105/lens-android-lsp2.patch',out/'lens-android-realpath.patch',out/'lens-android-lsp-cold-cache.patch']
    for patch in patches:
        for check in (True,False):
            argv=['git','-c','core.autocrlf=false','apply']+(['--check'] if check else [])+[str(patch)]
            p=subprocess.run(argv,cwd=lens,capture_output=True)
            if p.returncode: raise RuntimeError(str(argv)+' '+p.stderr.decode(errors='replace'))
    if digest(lens/'dist/index.js')!='922fb95ae85540eaeaf8afc0eac00f9fdfc8c7dbd3e98a9618b6069cdf73dcb3': raise RuntimeError('candidate mismatch')
    lsp=root/'lsp'
    for item in packages:
        dest=lsp/item['name']
        with tarfile.open(offline/item['file'],'r:gz') as t:
            members=t.getmembers()
            if any(m.issym() or m.islnk() or not m.name.startswith('package/') for m in members): raise RuntimeError('unexpected LSP member')
            for m in members:
                m.name=m.name[len('package/'):]
                if m.name: t.extract(m,dest,filter='data')
    inputs=[]
    for r in graph['packages']:
        if not r['present_in_fixed_archive'] or r['os'] is not None: continue
        base=npm/r['lock_path']
        for p in base.rglob('*'):
            if p.is_symlink(): raise RuntimeError('unexpected symlink '+str(p))
            if p.is_file(): inputs.append(('package/npm/'+p.relative_to(npm).as_posix(),p,r['lock_path']))
    for item in packages:
        base=lsp/item['name']
        for p in base.rglob('*'):
            if p.is_symlink(): raise RuntimeError('unexpected LSP symlink')
            if p.is_file(): inputs.append(('package/tools/node_modules/'+item['name']+'/'+p.relative_to(base).as_posix(),p,item['name']+'@'+item['version']))
    inputs.sort(key=lambda row:row[0])
    archive=out/'lens-assets-candidate.tgz'
    with archive.open('wb') as raw, gzip.GzipFile(fileobj=raw,mode='wb',mtime=0,filename='') as gz, tarfile.open(fileobj=gz,mode='w') as tar:
        for name,p,source in inputs:
            data=p.read_bytes()
            info=tarfile.TarInfo(name); info.size=len(data); info.mode=0o644; info.mtime=0; info.uid=info.gid=0; info.uname=info.gname=''
            tar.addfile(info,io.BytesIO(data))
            rows.append({'path':name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'source':source})
    result={'scope':'unvalidated Android lens asset candidate; CLI native ELF is separate; no Windows native packages','archive_sha256':digest(archive),'archive_bytes':archive.stat().st_size,'fixed_npm_sha256':digest(fixed),'patches':[{'path':str(p),'sha256':digest(p)} for p in patches],'lsp_sources':packages,'files':rows}
    (out/'lens-assets-candidate.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('files',len(rows),'bytes',archive.stat().st_size,'sha256',result['archive_sha256'])
