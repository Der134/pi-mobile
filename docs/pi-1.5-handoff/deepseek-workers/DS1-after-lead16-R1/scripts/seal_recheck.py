
import json, hashlib, os
from pathlib import Path
D = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda: f.read(1<<20), b''): h.update(b)
    return h.hexdigest()

manifest = json.loads((D/'SHA256.json').read_text(encoding='utf-8'))
entries = manifest['entries']
print('manifest: files=%s bytes=%s aggregate=%s' % (manifest['files'], manifest['bytes'], manifest['aggregate']))
print('entries len =', len(entries))
listed = {e['path']: e for e in entries}
mismatch=[]; missing=[]; totalBytes=0
for e in entries:
    p = D / e['path']
    if not p.exists(): missing.append(e['path']); continue
    h = sha(p); sz = p.stat().st_size
    totalBytes += sz
    if h != e['sha256'] or sz != e['bytes']:
        mismatch.append({'path': e['path'], 'expected': e['sha256'], 'actual': h, 'bytesClaimed': e['bytes'], 'bytesActual': sz})
print('missing from disk =', len(missing), missing[:5])
print('hash/size mismatches =', len(mismatch))
for m in mismatch[:5]: print('   ', m)
print('sum bytes of listed =', totalBytes, 'claim =', manifest['bytes'], 'equal =', totalBytes==manifest['bytes'])
# aggregate
cat = ''.join(listed[p]['sha256'] for p in sorted(listed))
print('recomputed aggregate =', hashlib.sha256(cat.encode()).hexdigest())
print('claimed aggregate    =', manifest['aggregate'])
print('aggregate equal =', hashlib.sha256(cat.encode()).hexdigest()==manifest['aggregate'])

# all files on disk vs listed
onDisk=[]
for p in sorted(D.rglob('*')):
    if p.is_file():
        onDisk.append(p.relative_to(D).as_posix())
extra=[p for p in onDisk if p not in listed]
absent=[p for p in listed if p not in set(onDisk)]
print()
print('files on disk =', len(onDisk), ' listed =', len(listed), ' extra(not listed) =', len(extra), ' absent =', len(absent))
for p in extra:
    fp = D/p
    print('  EXTRA %-42s bytes=%-8d sha256=%s' % (p, fp.stat().st_size, sha(fp)))
print()
# self hashes
sj = D/'SHA256.json'
print('SHA256.json bytes=%d sha256=%s' % (sj.stat().st_size, sha(sj)))
sv = D/'checks/SHA256-VERIFY.json'
print('checks/SHA256-VERIFY.json bytes=%d sha256=%s' % (sv.stat().st_size, sha(sv)))
print('SHA256-VERIFY content =', sv.read_text(encoding='utf-8').replace('\n',' '))
print()
# what does selfSha256 hash?
claim = json.loads(sv.read_text(encoding='utf-8'))['selfSha256']
cands = {
 'sha256(SHA256.json)': sha(sj),
 'sha256(hex string of manifest sha)': hashlib.sha256(sha(sj).encode()).hexdigest(),
 'manifest aggregate': manifest['aggregate'],
 'sha256(aggregate text)': hashlib.sha256(manifest['aggregate'].encode()).hexdigest(),
}
for k,v in cands.items():
    print('  %-40s %s  match=%s' % (k, v, v==claim))
print()
# directory census for counting-rule recheck
from collections import Counter
c = Counter()
for p in onDisk:
    parts = p.split('/')
    key = parts[0] if len(parts)==1 else (parts[0]+'/' if parts[0]!='checks' else 'checks/'+('/'.join(parts[1:-1]) if len(parts)>2 else ''))
    c[key]+=1
print('census:')
for k,v in sorted(c.items()): print('  %-28s %d' % (k,v))
print()
print('bytes on disk =', sum((D/p).stat().st_size for p in onDisk))
