import pathlib, shutil
out=pathlib.Path(__file__).resolve().parent
root=pathlib.Path((out/'temp-path.txt').read_text().strip())
src=pathlib.Path(r'F:\flutter-sdk')
dst=root/'flutter-sdk'
items=['bin/internal','bin/cache/dart-sdk','bin/cache/artifacts/engine/windows-x64','bin/cache/artifacts/engine/common','bin/cache/artifacts/material_fonts','bin/cache/artifacts/gradle_wrapper','bin/cache/pkg','packages']
dst.mkdir(exist_ok=False)
for name in items:
    target=dst/name
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copytree(src/name,target)
    print('copied',name,flush=True)
for p in (src/'bin/cache').iterdir():
    if p.is_file() and p.name not in ('lockfile','flutter.bat.lock'):
        shutil.copy2(p,dst/'bin/cache'/p.name)
for name in ['LICENSE','PATENT_GRANT','pubspec.yaml']:
    shutil.copy2(src/name,dst/name)
print('finished',dst,flush=True)
