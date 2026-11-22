
import zipfile, collections
from pathlib import Path
ZIP = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
zf = zipfile.ZipFile(ZIP)
infos = zf.infolist()
print('members =', len(infos))
tops = collections.Counter()
for i in infos:
    parts = i.filename.split('/')
    tops[parts[0] if len(parts)>1 else '.'] += 1
print('top-level:', dict(tops))
print()
print('== .dart_tool / pubspec / test dirs ==')
for i in infos:
    n=i.filename
    if '.dart_tool' in n or n.endswith('pubspec.yaml') or n.endswith('pubspec.lock') or n.startswith('app/test/host/') or n.endswith('package_config.json'):
        print('  %-70s %10d' % (n, i.file_size))
print()
print('== largest 15 members ==')
for i in sorted(infos, key=lambda x:-x.file_size)[:15]:
    print('  %-72s %12d' % (i.filename, i.file_size))
print()
print('== app/ subtree size summary ==')
tot=0; cnt=0; assets=0
for i in infos:
    if i.filename.startswith('app/'):
        tot+=i.file_size; cnt+=1
        if i.filename.startswith('app/assets/'): assets+=i.file_size
print('app/ files=%d bytes=%d ; app/assets bytes=%d' % (cnt, tot, assets))
