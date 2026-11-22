from pathlib import Path
import copy, hashlib, json, sys, tempfile

out=Path(__file__).resolve().parent
work=Path(json.loads((out/'WORK.json').read_text())['root'])
sys.path.insert(0,str(work/'delivery/tools'))
from ds3r1.negatives import make_config, make_device
from ds3r1.fakeworld import FakeWorld
import ds3r1.transport as module
def forbidden(*args,**kwargs):raise AssertionError('real subprocess forbidden')
module.subprocess.run=forbidden

class StateWorld(FakeWorld):
    def __init__(self,cfg,transform=None,**options):
        super().__init__(cfg,**options);self.transform=transform
    def _do_send(self):
        local=self.composer.startswith('/probe-state ')
        super()._do_send()
        if local and self.probe_state and self.transform:self.transform(self.probe_state)

rows=[]
cases=[
    ('wrong-model',None,{'model':'unapproved-synthetic-model','chip_provider':'probe-c1-r2'},False),
    ('wrong-provider',None,{'provider':'probe-other','chip_provider':'probe-c1-r2'},False),
    ('stale-nonce',lambda s:s.update(requestNonce='old-response-nonce'),{},False),
    ('failed-response',lambda s:s.update(ok=False),{},False),
    ('bool-generation',lambda s:s.update(generationId=True),{},False),
    ('bool-schema',lambda s:s.update(schemaVersion=True),{},False),
    ('missing-leaf',lambda s:s.pop('leafId'),{},False),
    ('wrong-package-path',lambda s:s.update(sessionFile=s['sessionFile'].replace('.debug/','.other/')),{},False),
    ('streaming-response',lambda s:s.update(isStreaming=True),{},False),
    ('compacting-response',lambda s:s.update(isCompacting=True),{},False),
    ('negative-stop-intent',lambda s:s.update(stopIntent=-1),{},False),
    ('fresh-empty-session',None,{},True),
]
for name,transform,options,expected in cases:
    root=Path(tempfile.mkdtemp(prefix=name+'-',dir=work/'tests-temp'))
    cfg=make_config(str(root));world=StateWorld(cfg,transform,**options)
    # A decoy is deliberately unreadable if the script tries to enumerate it.
    world.other_sessions['files/pihome/sessions/decoy/private.jsonl']=b'PRIVATE-DECOY-NOT-TO-BE-READ\n'
    dev,transport=make_device(cfg,world);dev.preflight(name);dev.type_text(name+'-type',cfg['promptSuccess'])
    result,error=None,None
    try:result=dev.send(name,cfg['promptSuccess'],'success',name)
    except Exception as exc:error=type(exc).__name__+': '+str(exc)
    enumerations=[c for c in transport.calls if any('find files/pihome/sessions' in str(part) for part in c)]
    decoy_reads=[c for c in transport.calls if 'files/pihome/sessions/decoy/private.jsonl' in c]
    actual=len(world.sends)==1
    if expected:
        assert actual and result['session']['path']==world.session_path and not error,(name,error)
    else:assert not actual and error,(name,error)
    assert not enumerations and not decoy_reads,name
    rows.append({'name':name,'passed':actual==expected,'expectedModelSends':1 if expected else 0,'actualModelSends':len(world.sends),'localProbeSends':len(world.local_probes),'enumerations':len(enumerations),'decoyReads':len(decoy_reads),'error':error})

# An old user conversation must not become a new run merely by selecting a model.
root=Path(tempfile.mkdtemp(prefix='existing-session-',dir=work/'tests-temp'))
cfg=make_config(str(root));world=StateWorld(cfg);world.session_users=['OLD USER MESSAGE'];world.user_ts=[1]
dev,tr=make_device(cfg,world);dev.preflight('existing');dev.type_text('existing-type',cfg['promptSuccess'])
error=None
try:dev.send('existing',cfg['promptSuccess'],'success','existing')
except Exception as exc:error=str(exc)
assert len(world.sends)==0 and 'dedicated empty session' in error
rows.append({'name':'existing-user-session','passed':True,'actualModelSends':0,'localProbeSends':len(world.local_probes),'error':error})

class BranchWorld(StateWorld):
    def _session_jsonl(self):
        data=[json.loads(line) for line in super()._session_jsonl().splitlines()]
        data.insert(3,{'type':'model_change','id':'other-branch','parentId':None,
                       'provider':'probe-other','modelId':'other-model'})
        return ('\n'.join(json.dumps(row,ensure_ascii=False) for row in data)+'\n').encode()
    def session_files(self):
        files=super().session_files()
        files[self.session_path]=self._session_jsonl()
        return files

for name,transform,expect in [
    ('explicit-leaf-over-file-order',lambda s:s.update(leafId='f06791f1'),True),
    ('missing-current-leaf',lambda s:s.update(leafId='missing-current-leaf'),False),
    ('wrong-header-id',lambda s:s.update(sessionId='wrong-session-id',leafId='f06791f1'),False),
]:
    root=Path(tempfile.mkdtemp(prefix=name+'-',dir=work/'tests-temp'))
    cfg=make_config(str(root));world=BranchWorld(cfg,transform)
    dev,tr=make_device(cfg,world);dev.preflight(name);dev.type_text(name+'-type',cfg['promptSuccess'])
    result,error=None,None
    try:result=dev.send(name,cfg['promptSuccess'],'success',name)
    except Exception as exc:error=str(exc)
    assert len(world.sends)==(1 if expect else 0),(name,error)
    if expect:assert result['session']['provider']==cfg['fakeProvider']
    rows.append({'name':name,'passed':True,'actualModelSends':len(world.sends),'localProbeSends':len(world.local_probes),'error':error})

# A branch-only change does not rewrite the file. It must still stop a later send.
root=Path(tempfile.mkdtemp(prefix='branch-selected-earlier-',dir=work/'tests-temp'))
cfg=make_config(str(root));world=StateWorld(cfg)
dev,tr=make_device(cfg,world);dev.preflight('branch');dev.type_text('first-type',cfg['promptSuccess'])
first=dev.send('branch-first',cfg['promptSuccess'],'success','branch-first')
world._advance();world.transform=lambda s:s.update(leafId='f06791f1')
world.composer=cfg['promptError'];error=None
try:dev.send('branch-second',cfg['promptError'],'error','branch-second',bound_session=first['session'])
except Exception as exc:error=str(exc)
assert len(world.sends)==1 and error
rows.append({'name':'branch-only-selection-before-next-send','passed':True,'actualModelSendsAfterFirst':len(world.sends),'localProbeSends':len(world.local_probes),'error':error})

root=Path(tempfile.mkdtemp(prefix='unexpected-draft-',dir=work/'tests-temp'))
cfg=make_config(str(root));world=StateWorld(cfg);dev,tr=make_device(cfg,world)
dev.preflight('draft');world.composer='UNEXPECTED PRIVATE DRAFT';error=None
try:dev.probe_current_state('draft')
except Exception as exc:error=str(exc)
assert world.composer=='UNEXPECTED PRIVATE DRAFT' and not world.local_probes and not world.sends and error
rows.append({'name':'resume-unexpected-draft-preserved','passed':True,'modelSends':0,'localProbeSends':0,'draftPreserved':True,'error':error})

report={'scope':'Actual modified Device with explicit fake transport, no real device/model/subprocess calls', 'tests':len(rows),'passed':sum(r['passed'] for r in rows),'results':rows}
(out/'PROBE-STATE-TESTS.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps({'tests':report['tests'],'passed':report['passed']}))
