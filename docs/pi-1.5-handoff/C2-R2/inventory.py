import hashlib
import json
from pathlib import Path

out=Path(__file__).resolve().parent
def info(p):
    if not p.is_file(): return {'path':str(p),'missing':True}
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
ts=Path(r'D:\Programs\Trae\resources\app\extensions\node_modules\typescript')
ndk=Path(r'D:\Android\sdk\ndk\28.2.13676358')
lens=Path(r'C:\Users\12648\.pi\agent\npm\node_modules\pi-lens')
paths=[ts/'package.json',ts/'lib/typescript.js',ts/'lib/tsserver.js',ts/'LICENSE.txt',
       ndk/'source.properties',ndk/'toolchains/llvm/prebuilt/windows-x86_64/bin/clang.exe',
       lens/'package.json',lens/'dist/index.js',Path(r'D:\Programs\nodejs\node.exe')]
files=[p for p in ts.rglob('*') if p.is_file()]
obj={'files':[info(p) for p in paths], 'typescript_tree':{'files':len(files),
      'bytes':sum(p.stat().st_size for p in files)},
     'typescript_package':json.loads((ts/'package.json').read_text(encoding='utf-8')),
     'candidate_status':'No Android binary or LSP server asset produced; no install manifest is approved.'}
(out/'asset-inventory.json').write_text(json.dumps(obj,indent=2),encoding='utf-8')
print(json.dumps({'typescript_tree':obj['typescript_tree'],'files':obj['files']},indent=2))
