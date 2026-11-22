
import json, hashlib
from pathlib import Path
DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R1'); ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R1-20261106-045537')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
def verify_once():
    man = json.loads((DELIV/'SHA256.json').read_text(encoding='utf-8'))
    bad=[]; missing=[]
    for e in man['entries']:
        p = DELIV/e['path']
        if not p.exists(): missing.append(e['path']); continue
        if p.stat().st_size!=e['bytes'] or sha(p)!=e['sha256']: bad.append(e['path'])
    cat = ''.join(e['sha256'] for e in man['entries'])
    agg = hashlib.sha256(cat.encode()).hexdigest()
    ondisk = sorted(p.relative_to(DELIV).as_posix() for p in DELIV.rglob('*') if p.is_file() and p.name!='SHA256.json')
    listed = [e['path'] for e in man['entries']]
    return {'entries':len(man['entries']),'missing':missing,'bad':bad,'aggregateMatches':agg==man['aggregate'],
            'unlisted':[p for p in ondisk if p not in set(listed)],
            'listedAbsent':[p for p in listed if p not in set(ondisk)],
            'listFileSha256':sha(DELIV/'SHA256.json'),'listBytes':(DELIV/'SHA256.json').stat().st_size,
            'totalBytes':sum(e['bytes'] for e in man['entries'])}
first = verify_once()
print('read1:', json.dumps(first, ensure_ascii=False))
second = verify_once()
print('read2:', json.dumps(second, ensure_ascii=False))
same_two_reads = first['listFileSha256']==second['listFileSha256'] and first['aggregateMatches'] and second['aggregateMatches'] and not second['unlisted'] and not second['bad'] and not second['missing']
rec = {'round':'DS1-after-lead16-R1',
       'method':'two independent reads; each read recomputes every listed file hash and the aggregate, and diffs the listed set against the directory',
       'read1':first,'read2':second,'twoReadsAgree':same_two_reads,
       'note':'this file is then included by re-sealing SHA256.json, followed by a final double read (see reseal section)'}
(DELIV/'checks'/'SEAL-VERIFICATION.json').write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding='utf-8')
print('two reads agree:', same_two_reads)

# re-seal so the verification record itself is covered
target = DELIV/'SHA256.json'
files = sorted(p for p in DELIV.rglob('*') if p.is_file() and p != target)
entries=[{'path':p.relative_to(DELIV).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in files]
man={'root':str(DELIV).replace('\\','/'),'files':len(entries),'bytes':sum(e['bytes'] for e in entries),
     'aggregate':hashlib.sha256(''.join(e['sha256'] for e in entries).encode()).hexdigest(),
     'algorithm':'sha256 over file bytes; aggregate = sha256 of the concatenated per-file hex digests in path order',
     'selfExcluded':'SHA256.json does not list itself (not self-contained)',
     'note':'re-sealed after checks/SEAL-VERIFICATION.json was added; final double read recorded in checks/SEAL-FINAL.json',
     'entries':entries}
target.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding='utf-8')
print('re-sealed: files=%d bytes=%d aggregate=%s' % (man['files'], man['bytes'], man['aggregate']))

final1 = verify_once(); final2 = verify_once()
final = {'round':'DS1-after-lead16-R1','fileCount':man['files'],'totalBytes':man['bytes'],'aggregate':man['aggregate'],
         'read1':final1,'read2':final2,
         'ok': final1==final2 and final1['aggregateMatches'] and not final1['bad'] and not final1['missing'] and not final1['unlisted'] and not final1['listedAbsent']}
(DELIV/'checks'/'SEAL-FINAL.json').write_text(json.dumps(final, ensure_ascii=False, indent=1), encoding='utf-8')
print('final double read ok=', final['ok'])
# and reseal once more so SEAL-FINAL.json is covered, then confirm stability
files = sorted(p for p in DELIV.rglob('*') if p.is_file() and p != target)
entries=[{'path':p.relative_to(DELIV).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in files]
man.update(files=len(entries), bytes=sum(e['bytes'] for e in entries),
           aggregate=hashlib.sha256(''.join(e['sha256'] for e in entries).encode()).hexdigest(), entries=entries)
target.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding='utf-8')
print('final seal: files=%d bytes=%d aggregate=%s' % (man['files'], man['bytes'], man['aggregate']))
