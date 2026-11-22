"""Check a real device-pulled C4-R2 fake models file; never reads auth or a device."""
import argparse
import hashlib
import json
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('actual_models',type=Path,help='Actual models.json pulled from this round isolated debug package')
p.add_argument('--stage',choices=['seed','saved','cleared'],required=True)
p.add_argument('--output',type=Path,required=True,help='Evidence JSON path in this round delivery')
args=p.parse_args()
here=Path(__file__).resolve().parent
actual_path=args.actual_models.resolve()
expected_path=here/('models.seed.json' if args.stage=='seed' else f'models.expected-{args.stage}.json')
# Prepared expectations are not an observation and may not be passed as one.
assert actual_path not in {x.resolve() for x in [here/'models.seed.json',here/'models.expected-saved.json',here/'models.expected-cleared.json']},'Pass the real pull output, not a prepared expectation'
raw=actual_path.read_bytes()
actual=json.loads(raw.decode('utf-8-sig'))
assert actual.get('probeC4R2Sentinel',{}).get('marker')=='C4-R2-BASEURL-731','Missing this round fake-config ownership marker; no values printed'
expected=json.loads(expected_path.read_text(encoding='utf8'))
assert actual==expected,'Unexpected JSON change: compare the isolated fake pull with the named expected fixture; no values printed'
provider=actual['providers']['openai']
result={'classification':'FACT','scope':'JSON value comparison only; UI action/package attribution requires the accompanying device evidence',
        'stage':args.stage,'actualPath':str(actual_path),'actualBytes':len(raw),'actualSha256':hashlib.sha256(raw).hexdigest(),
        'expectedPath':str(expected_path),'expectedSha256':hashlib.sha256(expected_path.read_bytes()).hexdigest(),
        'semanticEquality':True,'baseUrlPresent':'baseUrl' in provider,'preserved':['root sentinel','$schema','provider name/api/headers/compat','models array including input/inputLimits/cost/compat','modelOverrides object including compat'],
        'authRead':False,'deviceActions':0,'notProven':['credential contents','credential deletion','model API availability','GUI/screenshot behavior','all 44 schema fields have independent controls']}
args.output.parent.mkdir(parents=True,exist_ok=True)
args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'classification':'FACT','stage':args.stage,'semanticEquality':True,'actualSha256':result['actualSha256'],'baseUrlPresent':result['baseUrlPresent']}))
