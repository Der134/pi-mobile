"""Read-only inspection of recorded device actions; never calls adb/device.py."""
from pathlib import Path
import ast
import hashlib
import json
import struct

OUT=Path(__file__).resolve().parent
R2=OUT.parent
source=(R2/'device.py').read_bytes()
text=source.decode('utf8')
ast.parse(text)
type_branch=text.split("elif args.action=='type':",1)[1]
guard=type_branch.index('assert args.text is not None')
replacement=type_branch.index("if args.replace:")
commands=(R2/'tablet/commands.jsonl').read_bytes()
records=[json.loads(line) for line in commands.decode('utf8').splitlines()]
(OUT/'commands.review-snapshot.jsonl').write_bytes(commands)
(OUT/'device.review-snapshot.py').write_bytes(source)
inputs=[]
for i,record in enumerate(records):
    argv=record['argv']
    if 'input' not in argv:continue
    at=argv.index('input')
    action=argv[at+1:]
    if not action or action[0] not in ['tap','text','keyevent','keycombination']:continue
    label=record['name']
    for suffix in ['-select-all','-delete','-text','-tap','-end']:
        if label.endswith(suffix):label=label[:-len(suffix)];break
    prior={r['name']:r for r in records[:i] if r['name'].startswith(label+'-')}
    focus_path=R2/'tablet'/f'{label}-focus.stdout'
    dimension_path=R2/'tablet'/f'{label}-dimension.stdout'
    focus=focus_path.read_text(encoding='utf8',errors='replace') if focus_path.exists() else ''
    line=next((v.strip() for v in focus.splitlines() if 'mCurrentFocus=' in v),'')
    dimensions=None
    if dimension_path.exists():
        png=dimension_path.read_bytes()
        if png[:8]==b'\x89PNG\r\n\x1a\n':dimensions=struct.unpack('>II',png[16:24])
    inputs.append({'name':record['name'],'exit':record['exit'],'action':action,'focus':line,
        'dimensions':dimensions,'priorFreshFocusDimensionLayout':all(label+k in prior and prior[label+k]['exit']==0 for k in ['-focus','-dimension','-layout']),
        'focusedDebugPackage':'com.pipocket.pipoc.debug/' in line,'dimensionAllowed':dimensions in [(3200,2136),(2136,3200)]})
result={'classification':'FACT','scope':'Recorded source/actions only; input delivery is not field persistence proof',
    'deviceScriptSha256':hashlib.sha256(source).hexdigest(),'textValidationBeforeReplace':guard<replacement,
    'commandsSnapshotSha256':hashlib.sha256(commands).hexdigest(),'commandsSnapshotRows':len(records),
    'commandsSnapshotLastAt':records[-1]['at'],
    'recordedInputs':inputs,'systemBackRecorded':any(x['action']==['keyevent','4'] for x in inputs),
    'reviewerDeviceActions':0,'allRecordedInputsHavePriorGate':all(x['priorFreshFocusDimensionLayout'] and x['focusedDebugPackage'] and x['dimensionAllowed'] and x['exit']==0 for x in inputs)}
(OUT/'DEVICE-SAFETY.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'sourceTextGuardBeforeReplace':guard<replacement,'recordedInputs':len(inputs),'allPriorGates':result['allRecordedInputsHavePriorGate'],'systemBack':result['systemBackRecorded']}))
