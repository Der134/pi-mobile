
import json, hashlib
from pathlib import Path
DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R2')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
manifest_path = DELIV/'SHA256.json'
record_path = DELIV/'checks/SEAL-VERIFY-FINAL.json'
declared = ['SHA256.json', 'checks/SEAL-VERIFY-FINAL.json']
excl = {manifest_path.resolve(), record_path.resolve()}
def entries(exclude):
    out=[]
    for p in sorted(DELIV.rglob('*')):
        if not p.is_file(): continue
        if p.resolve() in exclude: continue
        out.append({'path': p.relative_to(DELIV).as_posix(), 'bytes': p.stat().st_size, 'sha256': sha(p)})
    return out
# 1) manifest excludes the manifest itself and the verification record (declared scope)
man_entries = entries(excl)
man = {'root': str(DELIV).replace('\\','/'), 'files': len(man_entries), 'bytes': sum(e['bytes'] for e in man_entries),
       'aggregate': hashlib.sha256(''.join(e['sha256'] for e in man_entries).encode()).hexdigest(),
       'algorithm': 'sha256 over file bytes; aggregate = sha256 of the concatenated per-file hex digests in path order',
       'scopeExcluded': declared,
       'scopeNote': 'SHA256.json cannot list itself; checks/SEAL-VERIFY-FINAL.json asserts this manifest, so it is excluded to keep the binding stable',
       'note': 'written by scripts/finalise-seal.py; the verification record binds manifestSha256 = sha256(SHA256.json) taken after this write',
       'entries': man_entries}
manifest_path.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding='utf-8')
manifest_sha = sha(manifest_path)
# 2) verification record: bind to the final manifest hash; it is outside the manifest scope
def verify_listed():
    m = json.loads(manifest_path.read_text(encoding='utf-8'))
    bad=[]; missing=[]
    for e in m['entries']:
        p = DELIV/e['path']
        if not p.exists(): missing.append(e['path']); continue
        if p.stat().st_size != e['bytes'] or sha(p) != e['sha256']: bad.append(e['path'])
    agg = hashlib.sha256(''.join(e['sha256'] for e in m['entries']).encode()).hexdigest()
    ondisk = sorted(p.relative_to(DELIV).as_posix() for p in DELIV.rglob('*') if p.is_file())
    listed = [e['path'] for e in m['entries']]
    return {'manifestSha256': sha(manifest_path), 'files': m['files'], 'bytes': m['bytes'],
            'aggregateClaim': m['aggregate'], 'aggregateRecomputed': agg, 'aggregateMatches': agg==m['aggregate'],
            'missing': missing, 'bad': bad, 'onDiskFiles': len(ondisk),
            'unlisted': [p for p in ondisk if p not in set(listed) and p not in declared],
            'listedAbsent': [p for p in listed if p not in set(ondisk)],
            'declaredExclusions': declared}
r1 = verify_listed(); r2 = verify_listed()
record = {
 'round': 'DS1-after-lead16-R2',
 'binding': 'manifestSha256 below is sha256(SHA256.json) taken after the final write; this record is excluded from that manifest by declared scope',
 'manifestPath': 'SHA256.json', 'manifestSha256': manifest_sha,
 'manifestSha256StableAcrossReads': r1['manifestSha256'] == r2['manifestSha256'] == manifest_sha,
 'files': man['files'], 'bytes': man['bytes'], 'aggregate': man['aggregate'],
 'scopeExcluded': declared,
 'read1': r1, 'read2': r2,
 'recomputeRecipe': 'sha256(SHA256.json) must equal manifestSha256; every listed row must re-hash; listed set + declared exclusions must equal the on-disk set',
}
record['ok'] = bool(r1 == r2 and not r1['bad'] and not r1['missing'] and not r1['unlisted'] and not r1['listedAbsent']
                    and r1['aggregateMatches'] and r1['manifestSha256'] == manifest_sha)
record_path.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding='utf-8')
# 3) after writing the record, re-read once more: the manifest must still be valid (record is excluded)
final = verify_listed()
record['postRecordRead'] = final
record['postRecordStillValid'] = bool(not final['bad'] and not final['missing'] and not final['unlisted'] and not final['listedAbsent'] and final['aggregateMatches'])
record['ok'] = bool(record['ok'] and record['postRecordStillValid'])
record_path.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps({'manifestSha256': manifest_sha, 'files': man['files'], 'bytes': man['bytes'], 'aggregate': man['aggregate'],
                  'ok': record['ok'], 'postRecordStillValid': record['postRecordStillValid'],
                  'unlisted': final['unlisted'], 'bad': final['bad']}, ensure_ascii=False, indent=1))
