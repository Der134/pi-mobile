import json
from pathlib import Path
root=Path(__file__).resolve().parent
def ends(path):
 x=json.loads((root/path).read_text(encoding='utf-8'))
 return [e['obj'] for e in x['transcript'] if e.get('obj',{}).get('type')=='tool_execution_end']
untrusted=ends('lens-host/lens-raw.json'); trusted=ends('lens-host-trusted/lens-raw.json')
def find(items,name):return [x for x in items if x.get('toolName')==name]
nav=find(trusted,'lsp_navigation');diag=find(trusted,'lens_diagnostics')
result=json.loads((root/'offline-lsp-replay/probe/result.json').read_text(encoding='utf-8'))
package=json.loads((root/'lsp-package-check.json').read_text(encoding='utf-8'))
def text(x):return '\n'.join(c.get('text','') for c in x.get('result',{}).get('content',[]))
checks={
 'archived_sri_and_lock':all(x['matches_archive_and_lock'] for x in package['packages']),
 'stdio_real_lsp_result':result['reason']=='complete' and result['serverVersion']=='5.3.0' and result['typescriptVersion']=='5.9.3' and result['definition'] and result['references']==3 and result['ts2322'],
 'untrusted_navigation_rejected':len(find(untrusted,'lsp_navigation'))>=1 and all(x.get('isError') and 'no_server' in text(x) for x in find(untrusted,'lsp_navigation')),
 'untrusted_file_unconfirmed':any(x.get('result',{}).get('details',{}).get('lspFilesUnconfirmed')==1 for x in find(untrusted,'lens_diagnostics')),
 'trusted_definition':any(not x.get('isError') and x.get('result',{}).get('details',{}).get('operation')=='definition' and x['result']['details'].get('resultCount')==1 for x in nav),
 'trusted_references':any(not x.get('isError') and x.get('result',{}).get('details',{}).get('operation')=='references' and x['result']['details'].get('resultCount')==3 for x in nav),
 'trusted_diagnostics_target_confirmed':any(x.get('result',{}).get('details',{}).get('lspFilesConfirmed')==1 and '[typescript:2322]' in text(x) for x in diag),
 'trusted_auxiliary_partial_disclosed':any(x.get('result',{}).get('details',{}).get('lspFilesPartiallyCovered')==1 for x in diag),
}
(root/'evidence-check.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print(json.dumps(checks,indent=2))
if not all(checks.values()):raise SystemExit(1)
