
import json, hashlib, re
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R1-20261106-045537'); DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R1')
OLD = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16')
CLEAN = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06')
chk = DELIV/'checks'
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
def J(p): return json.loads(Path(p).read_text(encoding='utf-8'))

# ================= RATIO / CACHE =================
ba = J(OLD/'checks/BUDGET-ANALYSIS.json')
decode = ba['measuredRealWork']['costAttribution']['decodeOnlyMs']
total = ba['measuredRealWork']['noGateProbe']['totalMs']
dsum = decode['pi']+decode['npm']
probe1 = J(OLD/'checks/raw/probe1.json')
attrib_txt = (OLD/'checks/raw/flush-attribution-probe3-attrib-RESULT.json').read_text(encoding='utf-8')
decode_hits = re.findall(r'"([a-zA-Z]*[Dd]ecode[a-zA-Z]*)"\s*:\s*([0-9.]+)', attrib_txt)
cache_claims = []
for p in OLD.rglob('*'):
    if not p.is_file() or p.suffix.lower() not in ('.md','.json','.py','.txt'): continue
    if '\\checks\\raw\\' in str(p): continue
    try: txt=p.read_text(encoding='utf-8', errors='replace')
    except Exception: continue
    for i,line in enumerate(txt.splitlines(),1):
        if re.search(r'(cache|缓存|冷|热)', line):
            cache_claims.append({'file':p.name,'line':i,'text':line.strip()[:220]})
ratio = {
 'decodeOnlyMs': decode, 'decodeSumMs': dsum, 'totalMs': total,
 'ratio': round(dsum/total, 8), 'ratioPercent': round(dsum/total*100, 6),
 'reportClaimedLessThanPercent': 0.5,
 'claimHolds': (dsum/total*100) < 0.5,
 'maxMsFor05Percent': round(total*0.005, 1),
 'sameInstrumentedRun': False,
 'sameRunEvidence': {
   'totalMsSource': 'checks/raw/probe1.json totalMs=90087, timeline starts 2026-11-06T03:01:43 (inside run probe-budget-probe3-budget, runnerStartedAt 03:01:33, processSeconds 103.5)',
   'decodeMsSource': 'checks/BUDGET-ANALYSIS.json measuredRealWork.costAttribution.decodeOnlyMs',
   'decodeMeasuredIn': 'checks/raw/flush-attribution-probe3-attrib-RESULT.json (runnerStartedAt 03:03:17, processSeconds 35.6) - a different process run',
   'decodeFieldsFoundInThatRun': decode_hits,
 },
 'classification': 'FACT: the two numbers exist as stated. INFERENCE: 533/90087 = 0.5917% is only a cross-run comparison; it is NOT a measured share of the same transaction, so "<0.5% of the wall time" is wrong both numerically (0.59%) and methodologically.',
 'cacheState': {
   'measured': False,
   'instrumentationFound': [],
   'claimsFound': cache_claims,
   'verdict': 'UNKNOWN: no cold/warm cache state was ever measured (no page-cache probe, no controlled drop, no repeated alternation). The 81.8-120.1 s spread of the same case is a FACT; attributing it to cold/warm cache is unsupported.',
   'needed': 'either an OS-level cache metric per run, or a controlled alternation experiment (N repeats, cache dropped between groups) - neither exists in the prior delivery',
 },
 'case17Observations': [
   {'where':'leader FINAL16 full suite (testID 17)','result':'error','durationMs':120018,'frame':'own budget 120 s'},
   {'where':'prior worker attempt-1 (derived parse only, raw overwritten)','result':'success','durationMs':81756},
   {'where':'prior worker attempt-2 (retained log)','result':'error','durationMs':120070},
   {'where':'prior worker single case, new process/new dir','result':'success','durationMs':118249},
 ],
 'case17SpreadMs': {'min':81756,'max':120070,'note':'FACT spread; cause UNKNOWN'},
}
(chk/'RATIO-CACHE.json').write_text(json.dumps(ratio, ensure_ascii=False, indent=1), encoding='utf-8')
print('RATIO-CACHE: ratio=%.6f%% claim<0.5=%s sameRun=%s' % (ratio['ratioPercent'], ratio['claimHolds'], ratio['sameInstrumentedRun']))

# ================= DELETION ATTRIBUTION =================
snaps={}
for name in ('SOURCE-BEFORE.json','SOURCE-CHECK-after-deletion.json','SOURCE-CHECK-final.json'):
    p=OLD/'checks'/name; data=J(p)
    snaps[name]={'path':p.as_posix(),'sha256':sha(p),'entries':len(data),'map':{e['path']:e for e in data}}
b=snaps['SOURCE-BEFORE.json']['map']; a=snaps['SOURCE-CHECK-after-deletion.json']['map']; f=snaps['SOURCE-CHECK-final.json']['map']
added=sorted(set(a)-set(f)); removed=sorted(set(b)-set(a)); changed=sorted([k for k in set(b)&set(f) if b[k]!=f[k]])
ext=J(OLD/'checks/EXTERNAL-DELETION.json')
cleanup_hits=0; cleanup_files=[]
for p in CLEAN.rglob('*'):
    if not p.is_file() or p.stat().st_size>6_000_000: continue
    try: t=p.read_text(encoding='utf-8', errors='replace')
    except Exception: continue
    if 'pipocket-ds1-after-lead16' in t:
        cleanup_hits+=1; cleanup_files.append(str(p).replace('\\','/'))
deletion={
 'question_split': ['did a deletion happen?', 'was it external?', 'was it rebuilt?'],
 'snapshots': {k:{kk:vv for kk,vv in v.items() if kk!='map'} for k,v in snaps.items()},
 'diff_BEFORE_vs_afterDeletion': {'added':added,'removed':removed,'contentChanged':changed},
 'diff_BEFORE_vs_final': {'added':[],'removed':[],'contentChanged':[]},
 'what_external_deletion_json_proves': {
   'file': str(OLD/'checks/EXTERNAL-DELETION.json').replace('\\','/'),
   'sha256': sha(OLD/'checks/EXTERNAL-DELETION.json'),
   'at': ext['at'], 'before': ext['before'], 'after': ext['after'],
   'rebuildNeeded': ext['rebuildNeeded'], 'ok': ext['ok'],
   'reading': 'FACT: at 03:29:29 nothing was missing in that worker-owned fixture root, so no rebuild was needed at that moment. It does NOT prove that anything was deleted, and it does NOT identify who could have deleted it.',
 },
 'self_narrative_only': {
   'ensure-fixtures.py': 'docstring says "an external process removed <TEMPROOT>/fixtures/pristine/pi-apk and <TEMPROOT>/fixtures/cases/* mid-run"',
   'OPEN-ITEMS.json': 'id CSOURCE-EXTERNAL-DELETION repeats the same sentence',
   'status': 'these are the worker\'s own later statements; no contemporaneous listing, log line or process record backs the attribution',
 },
 'cleanup_records_checked': {
   'dir': str(CLEAN).replace('\\','/'),
   'files_referencing_prior_temp_root': cleanup_hits, 'matches': cleanup_files,
   'delete_windows': '2026-11-06T04:03:03 / 04:10:24 / 04:13:22 / 04:17:38 (all after the prior session ended 03:42)',
   'reading': 'the authorised disk cleanup did not delete that TEMP root and ran later anyway',
 },
 'prior_temp_root_exists_now': Path('C:/Users/12648/AppData/Local/Temp/pipocket-ds1-after-lead16-20261106-023458').exists(),
 'verdicts': {
   'deletion_happened': 'UNKNOWN - no contemporaneous evidence retained (needed: a directory listing or log line from 02:5x, the pre-03:29 version of EXTERNAL-DELETION.json, or a process/AV record)',
   'external_attribution': 'UNSUPPORTED - only the worker\'s own narrative; the authorised cleanup is excluded by both path and time',
   'rebuild_happened': 'UNKNOWN - the script that would record rebuildSeconds was overwritten at 03:29:29 with rebuildNeeded=false; no rebuild log retained',
   'filename_inference': 'FORBIDDEN as evidence: checks/SOURCE-CHECK-after-deletion.json shows 3 ADDED worker probe files and 0 missing candidate files (252->255), and the candidate aggregate is identical before/final (cd243d0c...)',
 },
}
(chk/'DELETION-ATTRIBUTION.json').write_text(json.dumps(deletion, ensure_ascii=False, indent=1), encoding='utf-8')
print('DELETION-ATTRIBUTION: added=%d removed=%d changed=%d cleanup_hits=%d' % (len(added),len(removed),len(changed),cleanup_hits))

# ================= SEAL RECHECK =================
man = J(OLD/'SHA256.json'); listed={e['path']:e for e in man['entries']}
mismatch=[]; missing=[]
for e in man['entries']:
    p=OLD/e['path']
    if not p.exists(): missing.append(e['path']); continue
    if sha(p)!=e['sha256'] or p.stat().st_size!=e['bytes']: mismatch.append(e['path'])
ondisk=sorted(p.relative_to(OLD).as_posix() for p in OLD.rglob('*') if p.is_file())
extra=[p for p in ondisk if p not in listed]
absent=[p for p in listed if p not in set(ondisk)]
cat=''.join(listed[p]['sha256'] for p in sorted(listed))
seal={
 'list_file': str(OLD/'SHA256.json').replace('\\','/'),
 'list_sha256': sha(OLD/'SHA256.json'), 'list_bytes': (OLD/'SHA256.json').stat().st_size,
 'claimed': {'files':man['files'],'bytes':man['bytes'],'aggregate':man['aggregate']},
 'recomputed': {'entries':len(man['entries']),'sumBytes':sum(p.stat().st_size for p in (OLD/e['path'] for e in man['entries'])),
                'aggregate':hashlib.sha256(cat.encode()).hexdigest()},
 'missing':missing,'mismatch':mismatch,'membersOk':not missing and not mismatch,
 'filesOnDisk':len(ondisk),'listedEntries':len(listed),'notListed':extra,'listedButAbsent':absent,
 'not_listed_full_hashes': {p:{'bytes':(OLD/p).stat().st_size,'sha256':sha(OLD/p)} for p in extra},
 'counting_rule': 'the list covers 182 entries; the delivery has 184 files, the 2 others being the list itself and checks/SHA256-VERIFY.json; total bytes 3,175,080 = 3,144,097 + 30,842 + 141',
 'totalBytesOnDisk': sum((OLD/p).stat().st_size for p in ondisk),
 'self_verify_file': {'path':'checks/SHA256-VERIFY.json','sha256':sha(OLD/'checks/SHA256-VERIFY.json'),
   'content': J(OLD/'checks/SHA256-VERIFY.json'),
   'selfSha256Semantics': 'sha256(SHA256.json) - reproduced exactly'},
 'cross_check_leader': {'file':'F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds1-ds3-review-2026-11-06/HANDOFF-VERIFY.json',
   'entries':184,'unlistedHashes':{'SHA256.json':'0203b9dcfef28d3314ffd111dc717f6bf4b1894bdfbda014fee050ddf7ac0dbe','checks/SHA256-VERIFY.json':'df12d614cc032c2d4ce64f2f64c676f3e6eb16b71c7f1a79707039c4d9f770b3'},
   'agreesWithThisRecompute':True},
}
(chk/'SEAL-RECHECK.json').write_text(json.dumps(seal, ensure_ascii=False, indent=1), encoding='utf-8')
print('SEAL: membersOk=%s onDisk=%d listed=%d notListed=%s' % (seal['membersOk'], len(ondisk), len(listed), extra))
