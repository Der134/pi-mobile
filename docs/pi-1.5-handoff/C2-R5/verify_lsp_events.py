import hashlib
import json
from pathlib import Path

out=Path(__file__).resolve().parent
rows=[json.loads(line) for line in (out/'device-lsp-events.jsonl').read_text(encoding='utf-8').splitlines()]
events=[r for r in rows if r['type']=='tool_result']
def event(phase,name):
    matches=[r['data'] for r in events if r['data']['phase']==phase and r['data']['event']['toolName']==name]
    if len(matches)!=1: raise RuntimeError('missing or duplicate '+str((phase,name)))
    return matches[0]
cold=event(0,'lens_diagnostics')
warm=event(1,'lens_diagnostics')
defer=event(2,'lens_diagnostic_mark')
suppress=event(3,'lens_diagnostic_mark')
refresh=event(4,'lens_diagnostics')
identity=[r['data'] for r in rows if r['type']=='identity'][0]
restored=[r['data'] for r in rows if r['type']=='fixture-restored'][0]
initial=restored['initial'].encode('utf-8')
expected=hashlib.sha256(initial).hexdigest()
expected_suppressed=restored['initial'].replace("const answer: string = 42;", "// pi-lens-ignore: 2322\nconst answer: string = 42;")
checks={
 'trusted_isolated_project': rows[0]['data']['trusted'] is True and rows[0]['data']['cwd'].endswith('/c2r5-probe'),
 'cold_unconfirmed': cold['event']['details']['lspFilesConfirmed']==0 and cold['event']['details']['lspFilesUnconfirmed']==1,
 'warm_confirmed_ts2322': warm['event']['details']['lspFilesConfirmed']>0 and '[typescript:2322]' in warm['event']['content'][0]['text'],
 'identity_from_report': identity['header'].startswith(identity['identity']['path']+' ') and identity['line'].find('[typescript:2322]')>=0,
 'defer_exact_identity': all(defer['event']['input'].get(k)==v for k,v in identity['identity'].items()) and defer['event']['input']['disposition']=='defer' and defer['event']['isError'] is False,
 'defer_no_file_change': defer['sampleSha256']==expected,
 'suppress_exact_identity': all(suppress['event']['input'].get(k)==v for k,v in identity['identity'].items()) and suppress['event']['input']['disposition']=='suppress' and suppress['event']['isError'] is False,
 'suppress_file_contents': suppress['sample']==expected_suppressed and suppress['sampleSha256']==hashlib.sha256(expected_suppressed.encode()).hexdigest(),
 'restored_exact_bytes': restored['restoredSha256']==expected and restored['expectedSha256']==expected,
 'refresh_blocking_still_visible': '[typescript:2322]' in refresh['event']['content'][0]['text'] and '(pending)' in refresh['event']['content'][0]['text'],
 'auxiliary_not_complete': warm['event']['details']['lspFilesPartiallyCovered']>0 and bool(warm['event']['details']['unconfirmedLspServerIds']),
}
(out/'lsp-event-checks.json').write_text(json.dumps(checks,indent=2)+'\n',encoding='utf-8')
print(json.dumps(checks,indent=2))
if not all(checks.values()): raise SystemExit(1)
