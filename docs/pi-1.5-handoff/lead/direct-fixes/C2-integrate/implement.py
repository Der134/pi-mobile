from pathlib import Path
import gzip,hashlib,io,json,shutil,tarfile

out=Path(__file__).resolve().parent
root=out.parents[4]
work=Path(json.loads((out/'work-root.json').read_text())['root'])
app=work/'repo/app'

def edit(path,before,after):
    p=app/path;b=p.read_bytes();crlf=b.count(b'\r\n')>0
    s=b.decode('utf8').replace('\r\n','\n');assert before in s,(path,before)
    s=s.replace(before,after);p.write_bytes(s.replace('\n','\r\n').encode('utf8') if crlf else s.encode('utf8'))

edit('lib/engine_asset_transaction.dart','    void Function()? beforeCommit,\n  }) async {','    void Function()? beforeCommit,\n    void Function(Directory)? validateStage,\n  }) async {')
edit('lib/engine_asset_transaction.dart','      beforeMarker?.call();\n      if (dest.existsSync()) {','      beforeMarker?.call();\n      validateStage?.call(stage);\n      if (dest.existsSync()) {')
edit('pubspec.yaml','  archive: ^4.3.0','  archive: ^4.3.0\n  crypto: ^3.0.7')
edit('pubspec.lock','  crypto:\n    dependency: transitive','  crypto:\n    dependency: "direct main"')

lens=work/'lens/package'
index=lens/'npm/node_modules/pi-lens/dist/index.js'
s=index.read_text(encoding='utf8');before='    TOOLS_DIR = path53.join(getGlobalPiLensDir(), "tools");'
assert s.count(before)==1
index.write_text(s.replace(before,'    TOOLS_DIR = process.platform === "android" && process.env.PIPOCKET_LENS_TOOLS_DIR ? process.env.PIPOCKET_LENS_TOOLS_DIR : path53.join(getGlobalPiLensDir(), "tools");'),encoding='utf8',newline='\n')
bindir=lens/'tools/node_modules/.bin';bindir.mkdir()
(bindir/'typescript-language-server').write_text("import('../typescript-language-server/lib/cli.mjs');\n",encoding='utf8')
(bindir/'tsc').write_text("require('../typescript/lib/tsc.js');\n",encoding='utf8')
notice=lens/'notices';notice.mkdir()
for language in ['bash','yaml']:
    p=root/f'docs/pi-1.5-handoff/lead/direct-fixes/C2-matrix/grammar-sources/tree-sitter-{language}.wasm.LICENSE'
    if p.exists():shutil.copyfile(p,notice/p.name)
asset=app/'assets/engine/lens-assets.tgz'
files={}
with asset.open('wb') as raw,gzip.GzipFile(fileobj=raw,mode='wb',mtime=0,filename='') as gz,tarfile.open(fileobj=gz,mode='w') as tar:
    for p in sorted(lens.rglob('*')):
        if not p.is_file():continue
        assert not p.is_symlink()
        data=p.read_bytes();name=p.relative_to(lens).as_posix();files[name]=hashlib.sha256(data).hexdigest()
        info=tarfile.TarInfo('package/'+name);info.size=len(data);info.mode=0o644;info.mtime=0
        tar.addfile(info,io.BytesIO(data))
native=root/'docs/pi-1.5-handoff/C2-R4/resume-20261105/artifacts/libast_grep-apk.so'
nativeSha=hashlib.sha256(native.read_bytes()).hexdigest()
assert nativeSha=='ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def'
nativeOut=app/'android/app/src/main/jniLibs/arm64-v8a/libast_grep.so';nativeOut.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(native,nativeOut)
manifest={'version':2,'piLensVersion':'4.4.8','archiveSha256':hashlib.sha256(asset.read_bytes()).hexdigest(),'nativeSha256':nativeSha,'files':files}
(app/'assets/engine/lens-assets-manifest.json').write_text(json.dumps(manifest,separators=(',',':')),encoding='utf8')
(out/'asset-build.json').write_text(json.dumps({'version':2,'files':len(files),'bytes':asset.stat().st_size,'sha256':manifest['archiveSha256'],'nativeBytes':native.stat().st_size,'nativeSha256':nativeSha},indent=2),encoding='utf8')
print(json.dumps({'files':len(files),'sha256':manifest['archiveSha256']}))
