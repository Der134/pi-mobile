from pathlib import Path
import hashlib,json,re
out=Path(__file__).resolve().parent;project=out.parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
common=(project/'docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/COMMON.md').read_text(encoding='utf8').replace('\r\n','\n').strip()
prompts=[]
for name in ['RETURN-DS1.md','RETURN-DS2.md','RETURN-DS3.md']:
    body=(out/name).read_text(encoding='utf8').replace('\r\n','\n').strip()
    assert body.endswith(common),name
    assert len(re.findall(r'^\d+\.',body,re.M))>=10
    prompts.append({'path':name,'fullCommonRules':True,'sha256':sha(out/name)})
required=['README.md','DS1-REVIEW.md','DS2-REVIEW.md','DS3-DS4-REVIEW.md','DS1-ROOT-REPRO.json','DS1-LOCK-FAILURE-HANG.json','DS2-PROOFS.json','DS2-RESET-PROOF.json','DS3-SCRIPT-PROBES.json','GATE-DS5-DS6.json','small-fix/static-capabilities.patch','small-fix/FINAL-CHECKS.json','corrected-docs/ds4-documentation.patch','CLEANUP.json','CLEANUP-READBACK.json']
assert all((out/n).is_file() for n in required)
r=json.loads((out/'DS1-ROOT-REPRO.json').read_text(encoding='utf8'))
assert r['realPiStillHoldsLock'] and r['unlockedWriteObserved'] and r['engineStatus']=='running'
assert 'shellPath' not in json.loads(r['afterBoth'])
r=json.loads((out/'DS2-PROOFS.json').read_text(encoding='utf8'))
assert r['failed_tool_events_accepted']['checks']['verdict']=='PASS'
assert r['unrelated_installed_apk_accepted']['verdict']=='PASS'
r=json.loads((out/'DS3-SCRIPT-PROBES.json').read_text(encoding='utf8'))['results']
assert r['failedLayoutStaleSendGate']['gateResult']=='allowed'
assert r['B-still-running']['status']=='PASS' and r['B-still-running']['terminal']['classification']=='STILL_RUNNING'
state={'root':(out/'root-status-before.txt').read_bytes()==(out/'root-status-after.txt').read_bytes(),'app':(out/'app-status-before.txt').read_bytes()==(out/'app-status-after.txt').read_bytes()}
assert all(state.values())
result={'kind':'AUDIT_ARTIFACT_CHECK_NOT_PRODUCT_ACCEPTANCE','prompts':prompts,'requiredEvidencePresent':True,'threeRejectionWitnessesVerified':True,'sharedTrackedStatusUnchanged':state,'devicesTouched':False,'cleanup':'Script signature policy rejected execution before deletion; roots retained, no bypass','productReleaseAccepted':False}
(out/'REVIEW-CHECKS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
files=[p for p in out.rglob('*') if p.is_file() and p.name!='SHA256.json' and '__pycache__' not in p.parts]
manifest={'scope':'This audit directory; excludes this manifest; original DS1–DS4 manifests remain unchanged','files':[{'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(files)]}
(out/'SHA256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
for repeat in range(2):
    for item in manifest['files']:
        p=out/item['path'];assert p.stat().st_size==item['bytes'] and sha(p)==item['sha256']
print(json.dumps({'auditDeliveryChecks':'PASS','memberCount':len(manifest['files']),'doubleRead':True,'sharedTrackedStatusUnchanged':True,'productAcceptance':False,'manifestSha256':sha(out/'SHA256.json')},ensure_ascii=False))
