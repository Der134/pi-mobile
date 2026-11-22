from pathlib import Path
import hashlib, json, io, shutil, sys, tarfile, zipfile

ROOT = Path(r"C:\Users\12648\AppData\Local\Temp\pi15-ds1r2-20261105-230106")
PROJECT = Path(r'F:\workspace\pi-mobile')
C3 = PROJECT/'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
PI_TGZ = PROJECT/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz'
NODE = Path(r'D:\Programs\nodejs\node.exe')
C3_SHA = '9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
PI_SHA = '65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def fnv(b):
    # 与 Dart engine_asset_transaction._hash 完全一致：64 位有符号回绕，
    # 高位置 1 时 toRadixString(16) 输出负号十六进制（真实安装 marker 即此格式）。
    v = 0xcbf29ce484222325
    for x in b:
        v = ((v ^ x) * 0x100000001b3) & 0xffffffffffffffff
    if v >= 1 << 63:
        v -= 1 << 64
    return ('-' + format(-v, 'x')) if v < 0 else format(v, 'x')

assert sha(C3) == C3_SHA
assert sha(PI_TGZ) == PI_SHA
assert NODE.exists()

pristine = ROOT/'pristine'
shutil.rmtree(pristine, ignore_errors=True)
pristine.mkdir(parents=True)
with tarfile.open(PI_TGZ) as t:
    t.extractall(pristine, filter='data')
pi = pristine/'pi-apk'
piVersion = json.loads((pi/'package.json').read_text(encoding='utf8'))['version']

with zipfile.ZipFile(C3) as z:
    npm_tgz = z.read('app/assets/engine/npm.tgz')
with tarfile.open(fileobj=io.BytesIO(npm_tgz)) as t:
    npm = pristine/'npm'
    for rel in ['package.json','bin/npm-cli.js','lib/cli.js']:
        m = next(m for m in t.getmembers() if m.isfile() and m.name.split('/',1)[-1] == rel)
        f = npm/rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(t.extractfile(m).read())
npmVersion = json.loads((npm/'package.json').read_text(encoding='utf8'))['version']

marker = {
    'assetVersion': 13, 'piVersion': piVersion, 'npmVersion': npmVersion,
    'piArchiveHash': 'w3-pi-tgz-fixture-archive-hash',
    'npmArchiveHash': 'c3-npm-tgz-fixture-archive-hash',
    'piCliHash': fnv((pi/'dist/bundle/cli.js').read_bytes()),
    'npmCliHash': fnv((npm/'bin/npm-cli.js').read_bytes()),
}
(pristine/'marker-valid.json').write_text(json.dumps(marker), encoding='utf8')
valid14 = json.dumps({'assetVersion': 14, 'piVersion': piVersion})
valid13 = json.dumps({'assetVersion': 13, 'piVersion': piVersion})
broken = '{not-json'

native = ROOT/'native'
shutil.rmtree(native, ignore_errors=True)
native.mkdir()
shutil.copyfile(NODE, native/'libnode.so')

holder = r'''import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const [modulePath,target,flag,holdMs]=process.argv.slice(2);
const {FileSettingsStorage}=await import(pathToFileURL(modulePath).href);
new FileSettingsStorage(path.dirname(target),path.dirname(target)).withLock('global',(text)=>{
 const settings=JSON.parse(text); settings.realPiWriter=1;
 fs.writeFileSync(flag,'held');
 Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,Number(holdMs));
 return JSON.stringify(settings);
});
'''
(ROOT/'holder.mjs').write_text(holder, encoding='utf8')

cases_dir = ROOT/'cases'
shutil.rmtree(cases_dir, ignore_errors=True)
cases_dir.mkdir(parents=True)
cases = []
def mk(name, kind, manifest, repair_manifest=None, repair=None):
    cdir = cases_dir/name
    support = cdir/'support'
    shutil.copytree(pi, support/'pi-apk')
    shutil.copytree(npm, support/'npm')
    if kind == 'held' and repair != 'marker-missing':
        (support/'.engine-assets-active.json').write_text(json.dumps(marker), encoding='utf8')
    settings = support/'pihome/settings.json'
    settings.parent.mkdir(parents=True, exist_ok=True)
    settings.write_text('{"sentinel":42}', encoding='utf8')
    if repair == 'jiti':
        src = support/'pi-apk/node_modules/jiti/package.json'
        (cdir/'jiti-restore.json').write_bytes(src.read_bytes())
        src.unlink()
    entry = {'name': name, 'kind': kind, 'dir': str(cdir), 'support': str(support),
             'settings': str(settings), 'manifest': manifest,
             'repairManifest': repair_manifest, 'repair': repair}
    if kind == 'held':
        entry['oldInstalled'] = repair != 'marker-missing'
    cases.append(entry)

mk('version-mismatch', 'held', valid14, valid13, None)
mk('bad-manifest', 'held', broken, valid13, None)
mk('missing-marker', 'held', valid14, valid13, 'marker-missing')
mk('incomplete-bundle', 'held', valid14, valid13, 'jiti')
# fresh: no runtime assets at all
def mk_fresh(name, manifest):
    cdir = cases_dir/name
    support = cdir/'support'
    settings = support/'pihome/settings.json'
    settings.parent.mkdir(parents=True, exist_ok=True)
    settings.write_text('{"sentinel":42}', encoding='utf8')
    cases.append({'name': name, 'kind': 'fresh', 'dir': str(cdir), 'support': str(support),
                  'settings': str(settings), 'manifest': manifest,
                  'repairManifest': None, 'repair': None})
mk_fresh('fresh', valid14)
mk_fresh('fresh-bad-manifest', broken)

node_str = str(NODE).replace('\\','/')
config = {'root': str(ROOT), 'node': node_str, 'piVersion': piVersion, 'npmVersion': npmVersion,
          'marker': marker, 'cases': cases}
(ROOT/'cases.json').write_text(json.dumps(config, indent=2), encoding='utf8')
print(json.dumps({'piVersion': piVersion, 'npmVersion': npmVersion, 'caseCount': len(cases),
                  'cases': [c['name'] for c in cases], 'pristinePiFiles': sum(1 for _ in pi.rglob('*') if _.is_file())}))