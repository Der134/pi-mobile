"""No-device rejection witnesses for DS3-R1 persistent state binding."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,tempfile
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3]
SOURCE=ROOT/'docs/pi-1.5-handoff/deepseek-workers/DS3-R1'
sys.path.insert(0,str(SOURCE/'tools'))
from ds3r1.negatives import make_config,make_device
from ds3r1.fakeworld import FakeWorld
from ds3r1.cases import CaseA
from ds3r1.device import Device
from ds3r1.transport import ScriptedTransport
work=Path(tempfile.mkdtemp(prefix='ds3r1-state-review-'))
cfg=make_config(str(work/'first'))
world=FakeWorld(cfg);dev,transport=make_device(cfg,world)
case=CaseA(cfg,dev,tag='LEGITIMATE-FIRST-CASE')
result=case.execute()
while result['status']=='PAUSED_FOR_VISUAL_REVIEW':
    result=case.execute(visual_approval=result['pendingVisual']['sha256'])
assert result['status']=='PASS'
changed=dict(cfg)
changed.update(deviceSerial='DIFFERENT-SERIAL',apkSha256=hashlib.sha256(b'DIFFERENT-APK').hexdigest())
newworld=FakeWorld(changed)
newtransport=ScriptedTransport(newworld.handler)
newdev=Device(changed,transport=newtransport)
newcase=CaseA(changed,newdev,tag='NEW-CASE-NEW-DEVICE')
newresult=newcase.execute()
assert newresult['status']=='PASS' and not newtransport.calls
assert newcase.run_state['tag']=='LEGITIMATE-FIRST-CASE'

# Start a fresh valid run, change installed bytes after visual pause, then
# resume.  Original preflight is not rerun, APK cache remains trusted.
cfg2=make_config(str(work/'resume'))
world2=FakeWorld(cfg2);dev2,transport2=make_device(cfg2,world2)
case2=CaseA(cfg2,dev2,tag='PAUSE-THEN-APK-REPLACED')
paused=case2.execute();assert paused['status']=='PAUSED_FOR_VISUAL_REVIEW'
replacement=b'DIFFERENT-INSTALLED-APK-AFTER-PAUSE'
def replaced_transport(argv):
    if len(argv)>3 and argv[3]=='pull':
        return {'exit':0,'side_effect':lambda:Path(argv[5]).write_bytes(replacement)}
    return world2.handler(argv)
transport2.handler=replaced_transport
calls_before=len(transport2.calls)
resumeddev=Device(cfg2,transport=transport2)
resumed=CaseA(cfg2,resumeddev,tag='PAUSE-THEN-APK-REPLACED')
result2=resumed.execute(visual_approval=paused['pendingVisual']['sha256'])
assert result2['status']=='PASS'
newcalls=transport2.calls[calls_before:]
assert not any('pull' in c for c in newcalls)

# UI provider differs, while latest session JSONL still has expected provider:
# gate only checks a probe-* prefix on the visible chip, not exact equality.
cfg3=make_config(str(work/'provider'))
class DifferentChipWorld(FakeWorld):
    def _layout_payload(self):
        payload=super()._layout_payload()
        for window in payload['windows']:
            for node in window['content']:
                if node.get('content-desc')=='probe-c1-r2':node['content-desc']='probe-other-provider'
        return payload
world3=DifferentChipWorld(cfg3);world3.composer='C1R2 large'
dev3,transport3=make_device(cfg3,world3);dev3.preflight('provider-preflight')
send3=dev3.send('PROVIDER-MISMATCH','C1R2 large','large','provider')
assert send3['sendObserved'] and len(world3.sends)==1
proof={'scope':'Original Device and CaseA; explicitly simulated transport; no real subprocess/device actions',
       'workRoot':str(work),
       'completedStateReused':{'firstCaseStatus':result['status'],'newCaseStatus':newresult['status'],'newTransportCalls':len(newtransport.calls),'newConfiguredSerial':changed['deviceSerial'],'oldSavedSerial':case.run_state['preflight']['serial'],'requestedTag':'NEW-CASE-NEW-DEVICE','actualSavedTag':newcase.run_state['tag']},
       'resumeUsesCachedApk':{'pausedStatus':paused['status'],'resumedStatus':result2['status'],'newCommandCount':len(newcalls),'newApkPulls':sum('pull' in c for c in newcalls),'cachedApk':resumeddev.installed_apk_verified,'simulatedInstalledApkSha256':hashlib.sha256(replacement).hexdigest(),'note':'Simulated transport now returns different APK bytes for any pull, but resumed workflow never requests them. No real installed package was changed.'},
       'visibleProviderMismatchAllowed':{'configuredProvider':cfg3['fakeProvider'],'visibleProvider':'probe-other-provider','sessionProvider':world3.provider,'sentCount':len(world3.sends),'sendObserved':send3['sendObserved']}}
(OUT/'DS3-STATE-PROOFS.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'stateReusePassWithZeroCalls':True,'resumeNoApkPull':True,'wrongVisibleProviderAllowed':True,'realDeviceActions':0}))
