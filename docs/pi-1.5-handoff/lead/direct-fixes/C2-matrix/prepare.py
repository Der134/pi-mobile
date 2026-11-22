from pathlib import Path
import hashlib,json,shutil,tarfile,tempfile

out=Path(__file__).resolve().parent
project=out.parents[4]
work=Path(tempfile.mkdtemp(prefix='pipocket-c2-matrix-direct-'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs=[
 ('engine',project/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz','65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'),
 ('fixed',project/'docs/pi-1.5-handoff/C3/fixed-npm.tgz','44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5'),
 ('candidate',project/'docs/pi-1.5-handoff/C2-R5/lens-assets-candidate.tgz','6563b91213bb4135591b174bc9df322b8f6bd6487da1c7adbbf57247bf97f0ed')]
records=[]
for name,p,expected in inputs:
    actual=sha(p);assert actual==expected
    with tarfile.open(p) as archive:
        members=archive.getmembers()
        assert all(not Path(m.name).is_absolute() and '..' not in Path(m.name).parts and not m.issym() and not m.islnk() and Path(m.name).name.lower()!='auth.json' for m in members)
        archive.extractall(work/name,filter='data')
    records.append({'name':name,'path':str(p),'sha256':actual,'files':len(members)})
for name in ['agent/extensions','home','cwd','tmp','logs','repro','lens-home/tools/node_modules/.bin']:(work/name).mkdir(parents=True,exist_ok=True)
shutil.copytree(work/'candidate/package/tools/node_modules',work/'lens-home/tools/node_modules',dirs_exist_ok=True)
node='D:/Programs/nodejs/node.exe'
for name,target in [('typescript-language-server','typescript-language-server/lib/cli.mjs'),('tsc','typescript/bin/tsc')]:
    (work/'lens-home/tools/node_modules/.bin'/(name+'.cmd')).write_text('@echo off\r\n"'+node+'" "%~dp0\\..\\'+target.replace('/','\\')+'" %*\r\n',encoding='ascii')
# Host-only native dependencies are copied from the original fixed package; the Android candidate stays unchanged.
candidate=work/'candidate/package/npm/node_modules'
host=work/'fixed/npm/node_modules'
for scope in ['@ast-grep/napi-win32-x64-msvc','@ast-grep/cli-win32-x64-msvc']:
    src=host/scope
    if src.exists():shutil.copytree(src,candidate/scope,dirs_exist_ok=True)
(work/'cwd/package.json').write_text('{"name":"c2-matrix-isolated","private":true}\n',encoding='utf8')
(work/'cwd/tsconfig.json').write_text('{"compilerOptions":{"strict":true,"noEmit":true},"include":["sample.ts"]}\n',encoding='utf8')
sample='export function alpha(value: number): number {\n  return value;\n}\nconst answer: string = 42;\nconst first = alpha(1);\nconst second = alpha(2);\n'
(work/'cwd/sample.ts').write_text(sample,encoding='utf8')
(work/'cwd/.pi').mkdir()
(work/'cwd/.pi/settings.json').write_text('{"project":{"trusted":true}}',encoding='utf8')
for name in ['w4-rpc.mjs','w1-faux.ts']:
    src=project/'docs/pi-1.5-handoff/W4/packages/evidence/repro'/name
    shutil.copyfile(src,work/('repro/'+name if name.endswith('.mjs') else 'agent/extensions/probe-faux.ts'))
(out/'INPUTS.json').write_text(json.dumps(records,indent=2),encoding='utf8')
(out/'temporary-root.json').write_text(json.dumps({'root':str(work),'hostOnly':True,'androidDevicesUsed':False},indent=2),encoding='utf8')
print(str(work))
