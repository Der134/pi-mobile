from pathlib import Path
import hashlib,json,sys

out=Path(__file__).resolve().parent
case=out/(sys.argv[1] if len(sys.argv)>1 else '.')
rows=[json.loads(x) for x in (case/'matrix-events.jsonl').read_text(encoding='utf8').splitlines()]
events=[x['data']['event'] for x in rows if x['type']=='tool_result']
rpc=json.loads((case/'matrix-rpc.json').read_text(encoding='utf8'))
wire={x['obj']['toolCallId']:x['obj'] for x in rpc['transcript'] if x['obj'].get('type')=='tool_execution_end'}
checks=[]
def check(name,condition):
 checks.append({'name':name,'ok':bool(condition)})
def find(name):return [x for x in events if x['toolName']==name]
def text(e):return '\n'.join(x.get('text','') for x in e['content'])
check('engine exits normally',rpc['exit']=={'code':0,'signal':None})
check('all event identities bind original RPC end frames',all(e['toolCallId'] in wire and wire[e['toolCallId']]['toolName']==e['toolName'] and wire[e['toolCallId']]['result']['content']==e['content'] for e in events))
names=['pi_lens_activate_tools','ast_grep_outline','ast_grep_search','ast_grep_replace','lsp_navigation','lens_diagnostics','lens_diagnostic_mark','symbol_search','module_report','project_report','read_symbol','read_enclosing','effective_config']
check('all 13 tools have at least one nonerror real result',all(any(not e.get('isError') for e in find(name)) for name in names))
read=find('read_symbol')[0];enclosing=find('read_enclosing')[0]
check('read_symbol returns alpha body and records read',read['details'].get('found') and read['details'].get('readRecorded') and 'return value;' in text(read))
check('read_enclosing uses a real function interior',enclosing['input']['line']==2 and enclosing['details'].get('startLine')==1 and enclosing['details'].get('endLine')==3 and 'return value;' in text(enclosing))
check('module_report fresh export exists',find('module_report')[0]['details'].get('exports')==1 and find('module_report')[0]['details'].get('staleness')=='fresh')
check('navigation real definition at alpha',any(e['details'].get('failureKind')=='success' and e['details'].get('resultCount')==1 and '"line":1,"character":17' in text(e) for e in find('lsp_navigation')))
check('AST exact two call sites',find('ast_grep_search')[0]['details'].get('matchCount')==2 and find('ast_grep_search')[0]['details'].get('truncated') is False)
replace=find('ast_grep_replace')
check('replace preview leaves bytes unchanged',replace[0]['details'].get('applied') is False and replace[0]['details'].get('matchCount')==2 and next(x for x in rows if x['type']=='tool_result' and x['data']['event']['toolCallId']==replace[0]['toolCallId'])['data']['sampleSha256']==rows[0]['data']['initialSha256'])
applied=next(x for x in rows if x['type']=='tool_result' and x['data']['event']['toolCallId']==replace[1]['toolCallId'])['data']
check('replace writes two calls',replace[1]['details'].get('applied') is True and applied['sample'].count('alphaRenamed(')==2)
restores=[x['data'] for x in rows if x['type'] in ['replace_restored','suppression_restored','fixture_final']]
check('all mutation restores preserve exact bytes',all(x.get('restoredSha256',x.get('sampleSha256'))==x['expectedSha256'] for x in restores) and len(restores)==3)
check('outline actual four syntax items',find('ast_grep_outline')[0]['details']=={'files':1,'items':4,'syntaxOnly':True})
check('symbol index returns alpha',any(e['details'].get('available') and e['details'].get('count')==1 and 'sample.ts' in text(e) for e in find('symbol_search')))
check('project cold result explicit then warm graph',find('project_report')[0]['isError'] is True and find('project_report')[0]['details'].get('available') is False and find('project_report')[-1]['details'].get('available') is True)
diagnostics=find('lens_diagnostics')
check('real TypeScript confirms file and TS2322',any(e['details'].get('lspFilesConfirmed')==1 and '[typescript:2322]' in text(e) and e['details'].get('totalBlocking')==1 for e in diagnostics))
mark=find('lens_diagnostic_mark')
check('defer and suppress use runtime identity',len(mark)==2 and [e['input']['disposition'] for e in mark]==['defer','suppress'] and all(not e.get('isError') and e['details'].get('anchor') for e in mark))
suppressed=next(x['data'] for x in rows if x['type']=='tool_result' and x['data']['event']['toolCallId']==mark[1]['toolCallId'])
check('suppress writes actual inline comment','// pi-lens-ignore: '+mark[1]['input']['rule'] in suppressed['sample'])
advisories=[e['details'].get('totalAdvisories') for e in diagnostics]
if case.name.startswith('host-canonical'):
 check('nonblocking defer affects next refresh',advisories[0]==3 and advisories[2]==2)
 check('nonblocking suppress affects next refresh',advisories[3]==1)
check('no diagnostic helper claims all auxiliary answered',all(e['details'].get('lspFilesPartiallyCovered')==1 and 'typos' in e['details'].get('unconfirmedLspServerIds',[]) for e in diagnostics))
result={'scope':'Windows only; real fixed pi1.5 and lens4.4.8 candidate, local faux model. Android not verified.','toolCount':len(names),'rpcFrames':len(rpc['transcript']),'checks':checks,'passed':sum(x['ok'] for x in checks),'total':len(checks),'diagnosticAdvisoriesByCall':advisories,'eventSha256':hashlib.sha256((case/'matrix-events.jsonl').read_bytes()).hexdigest(),'rpcSha256':hashlib.sha256((case/'matrix-rpc.json').read_bytes()).hexdigest()}
(case/'MATRIX-CHECKS.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print(json.dumps({'passed':result['passed'],'total':result['total'],'failed':[x['name'] for x in checks if not x['ok']]}))
raise SystemExit(0 if result['passed']==result['total'] else 1)
