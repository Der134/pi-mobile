import copy
import hashlib
import json
from pathlib import Path

out = Path(__file__).parent
source = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R1/checks/MATRIX-SUMMARY.json')
original = json.loads(source.read_text(encoding='utf-8'))
fixed = copy.deepcopy(original)
changed = []
for row in fixed['tools']['perTool']['lens_diagnostics']['rows']:
    if row['callId'] in [6,16,18]:
        details = row['details']
        if (details['totalBlocking'],details['totalErrors'],details['totalWarnings'],details['totalAdvisories']) != (2,2,0,0):
            raise ValueError('Raw diagnostic counts changed')
        previous = {k:row[k] for k in ['blockingCount','advisoryCount','blockingRules','advisoryRules']}
        row.update(blockingCount=2,advisoryCount=0,blockingRules=['typescript:2322','typescript:6133'],advisoryRules=[])
        changed.append({'callId':row['callId'],'before':previous,'after':{k:row[k] for k in previous}})
for row in fixed['lspEvidence']:
    if row['callId'] in [6,16,18]:
        row.update(blockingRules=['typescript:2322','typescript:6133'],advisoryRules=[])
fixed['notes'] = [note.replace('TS6133 (advisory)','TS6133 (blocking in this recorded lens response)') for note in fixed['notes']]
fixed['classification'] = 'Leader correction of derived severity fields only; original raw results unchanged. Invocation does not mean success.'
(out/'MATRIX-SUMMARY-corrected.json').write_text(json.dumps(fixed,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
tools = fixed['tools']['perTool']
status = {'toolsWithAtLeastOneSuccess':sorted(k for k,v in tools.items() if v['okCount']>0),
          'toolsWithOnlyErrors':sorted(k for k,v in tools.items() if v['okCount']==0),
          'finalState':fixed['finalState']}
(out/'DS2-SUMMARY-CORRECTION.json').write_text(json.dumps({'source':str(source),'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),
    'changes':changed,'status':status,'scope':'Separate derived projection; sealed original and raw session untouched. Navigation fallback remains a limited result.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(status,ensure_ascii=False))
