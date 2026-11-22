from pathlib import Path
from types import SimpleNamespace
import hashlib,json,sys
out=Path(__file__).resolve().parent
work=Path(json.loads((out/'WORK.json').read_text())['root'])
sys.path.insert(0,str(work/'delivery/tools'))
from ds3r1.session_probe import SessionProbe
source=out.parent/'DEBUG-STATE-ACTUAL-RUNTIME.json'
raw=source.read_bytes();document=json.loads(raw)
calls=[]
def read_state(name,argv,timeout):
    calls.append({'name':name,'argv':argv})
    assert argv==['exec-out','run-as','com.pipocket.pipoc.debug','cat','files/ds6-current-state.json']
    return SimpleNamespace(exit=0,stdout=raw,stderr=b'')
actual=SessionProbe(read_state,'com.pipocket.pipoc.debug').current_state(document['requestNonce'])
assert actual['path']=='files/pihome/sessions/probe.jsonl'
assert actual['sessionId']==document['sessionId'] and actual['leafId']==document['leafId']
assert actual['model']==document['model'] and actual['generationId']==document['generationId']
(out/'ACTUAL-RUNTIME-CONSUMER.json').write_text(json.dumps({'scope':'Actual root SessionManager projection bytes consumed by actual Python parser through fake read-only file transport; root runtime itself used explicit fake process boundary, not Android; recorded completedAtMs is historical controlled test value, not a current device freshness claim','source':str(source),'sourceSha256':hashlib.sha256(raw).hexdigest(),'parserAccepted':True,'path':actual['path'],'calls':calls},indent=2),encoding='utf8')
print(json.dumps({'actualProjectionAccepted':True,'sourceSha256':hashlib.sha256(raw).hexdigest()}))
