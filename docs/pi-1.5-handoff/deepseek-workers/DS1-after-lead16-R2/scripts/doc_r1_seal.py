
import json, hashlib, shutil
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R2-20261106-104754'); DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R2')
R1 = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R1')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
# copy scripts (analysis + drivers) into the delivery for reproducibility
(DELIV/'scripts').mkdir(parents=True, exist_ok=True)
for p in sorted((ROOT/'scripts').glob('*')):
    if p.is_file(): shutil.copy2(p, DELIV/'scripts'/p.name)
seal_final = json.loads((R1/'checks/SEAL-FINAL.json').read_text(encoding='utf-8'))
r1_manifest = R1/'SHA256.json'
rec = {
 'question': 'can the R1 checks/SEAL-FINAL.json serve as the final verification credential for the R1 manifest?',
 'verdict': 'NO (FACT)',
 'r1SealFinalPath': str(R1/'checks/SEAL-FINAL.json').replace('\\','/'),
 'r1SealFinalSha256': sha(R1/'checks/SEAL-FINAL.json'),
 'r1SealFinalRecords': {
   'preSeal': seal_final.get('preSeal'),
   'finalManifest': seal_final.get('finalManifest'),
   'sha256JsonSha256AtRead': ((seal_final.get('twoReadVerification') or {}).get('read1') or {}).get('sha256JsonSha256'),
 },
 'r1ManifestNowSha256': sha(r1_manifest),
 'whyItIsNotACredential': [
   'the record stores a pre-seal aggregate/byte total and a "finalManifest" block, but SHA256.json was rewritten after SEAL-FINAL.json was written, so the numbers inside the record do not describe the shipped bytes',
   'the record never states "this file is excluded from the manifest scope"; R1 SHA256.json covers 123 files and SEAL-FINAL.json is one of them, so re-sealing changes the very manifest the record points at',
   'a reader cannot recompute the binding from the record alone'
 ],
 'r2BindingRule': {
   'manifestScope': 'SHA256.json covers every delivery file except SHA256.json itself and checks/SEAL-VERIFY-FINAL.json (declared exclusion)',
   'verificationRecord': 'checks/SEAL-VERIFY-FINAL.json records manifestSha256 = sha256(SHA256.json) taken AFTER the final write, plus files/bytes/aggregate, plus two independent re-reads of every listed member',
   'recomputeRecipe': 'sha256(SHA256.json) must equal checks/SEAL-VERIFY-FINAL.json.manifestSha256; every listed row must re-hash; the listed set must equal the on-disk set minus the two declared exclusions',
 },
}
(DELIV/'checks/R1-SEAL-ISSUE.json').write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding='utf-8')
print('R1 seal issue written; r1 manifest sha now =', rec['r1ManifestNowSha256'])
print('R1 SEAL-FINAL finalManifest =', json.dumps(rec['r1SealFinalRecords']['finalManifest'], ensure_ascii=False))
print('copied scripts =', len(list((DELIV/'scripts').glob('*'))))
