from pathlib import Path
import json,sys,tempfile
out=Path(__file__).resolve().parent
work=Path(json.loads((out/'WORK.json').read_text())['root'])
tree=work/'delivery';sys.path.insert(0,str(tree/'tools'))
from ds3r1.negatives import make_config,make_device
from ds3r1.fakeworld import FakeWorld
root=Path(tempfile.mkdtemp(prefix='draft-red-',dir=work/'tests-temp'))
cfg=make_config(str(root));world=FakeWorld(cfg);dev,tr=make_device(cfg,world)
dev.preflight('draft');world.composer='UNEXPECTED PRIVATE DRAFT'
dev.probe_current_state('draft')
assert world.composer==''
(out/'RESUME-DRAFT-RED.json').write_text(json.dumps({'scope':'Explicit fake transport, actual probe method; no device','before':'UNEXPECTED PRIVATE DRAFT','after':world.composer,'modelSends':len(world.sends),'localProbeSends':len(world.local_probes)},indent=2),encoding='utf8')
path=tree/'tools/ds3r1/device.py';data=path.read_bytes();eol='\r\n' if b'\r\n' in data else '\n'
old='''    def probe_current_state(self, tag, restore_prompt="", bound_session=None):
        nonce = uuid.uuid4().hex'''.replace('\n',eol).encode()
new='''    def probe_current_state(self, tag, restore_prompt="", bound_session=None):
        ready = self.snapshot(tag + "-baseline")
        if (ready.page() != "chat" or ready.composer is None or ready.stop_visible
                or ready.composer_text != restore_prompt):
            raise GateBlocked(["local state query requires the exact expected idle composer"])
        provider_reasons = self._provider_blockers(ready)
        if provider_reasons:
            raise GateBlocked(provider_reasons)
        nonce = uuid.uuid4().hex'''.replace('\n',eol).encode()
assert data.count(old)==1;path.write_bytes(data.replace(old,new))
print('Protected unexpected composer drafts before local probes')
