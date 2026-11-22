import hashlib, json, tarfile, zipfile
from pathlib import Path
WS=Path(r'D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd'); EV=WS/'evidence'
SRC=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
def sha_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
res={'zip':{'sha256':sha_file(SRC),'bytes':SRC.stat().st_size}}
with zipfile.ZipFile(SRC) as z:
    res['zip']['members']=len(z.infolist()); res['zip']['testzip']=z.testzip()
    out=WS/'work'/'source'; out.mkdir(parents=True, exist_ok=True); z.extractall(out)
lens=WS/'work'/'lens-tree'; lens.mkdir(parents=True, exist_ok=True)
with tarfile.open(WS/'work'/'source'/'app'/'assets'/'engine'/'lens-assets.tgz','r:gz') as t:
    res['lens']={'members':len(t.getmembers())}; t.extractall(lens, filter='data')
for name,dest in (('pi.tgz','pi-tree'),('npm.tgz','npm-tree')):
    d=WS/'work'/dest; d.mkdir(parents=True, exist_ok=True)
    with tarfile.open(WS/'work'/'source'/'app'/'assets'/'engine'/name,'r:gz') as t: t.extractall(d, filter='data')
res['key']={k:{'sha256':sha_file(WS/'work'/'source'/'app'/'assets'/'engine'/k)} for k in ('lens-assets.tgz','pi.tgz','npm.tgz','engine_manifest.json')}
res['key']['native']={'sha256':sha_file(WS/'work'/'source'/'app'/'android'/'app'/'src'/'main'/'jniLibs'/'arm64-v8a'/'libast_grep.so')}
(EV/'extract-r3.json').write_text(json.dumps(res,indent=2),encoding='utf-8')
print(json.dumps(res, indent=1)[:1500])
