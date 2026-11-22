from pathlib import Path
import json,hashlib,datetime
root=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
p=root/'lens-v6-raw/1793975640442613900-66b1a3c8772f42398661b8ca707157f3.jsonl'
intervention=root/'lens-v6-child-intervention.json'
fixture=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-R2/ds6/fixture/matrix-faux.ts')
sample=fixture.parent/'sample.initial.ts'
sha=lambda b:hashlib.sha256(b).hexdigest()
b=p.read_bytes();rows=[json.loads(x) for x in b.splitlines() if x.strip()]
old=(root/'lens-v6-raw/1793975449305932100-a0843a1117214e78bd4a672633be2046.jsonl').read_bytes()
assert b.endswith(b'\n') and b.startswith(old)
assert [x['seq'] for x in rows]==list(range(1,len(rows)+1))
assert len({x['run_id'] for x in rows})==len({x['nonce'] for x in rows})==len({x['series_id'] for x in rows})==1
assert sha(fixture.read_bytes())=='ff9b68785e6dcc1f3543f9702d824a1dca6b0047b916c861c82cd450b47de725'
assert sha(sample.read_bytes())=='d68fa6883a3d683bd59304d82c787270756f04fc1a1c3637bed0eadec553e7d6'
byid={r['data']['callId']:r for r in rows if r['type']=='tool_result'}
assert sorted(byid)==list(range(1,22))
expected=['pi_lens_activate_tools','read_symbol','read_enclosing','module_report','lsp_navigation','lens_diagnostics','effective_config','ast_grep_search','ast_grep_replace','ast_grep_outline','symbol_search','project_report','lens_diagnostic_mark']
tools={}
for name in expected:
 calls=[r for r in byid.values() if r['data']['toolName']==name]
 assert calls
 tools[name]={'calls':[{'id':r['data']['callId'],'seq':r['seq'],'atMs':r['at'],'isError':r['data']['isError']} for r in calls],
              'hasNonErrorResult':any(not r['data']['isError'] for r in calls)}
notes={
 'pi_lens_activate_tools':'call 1 first; explicit five tool names; says available next turn',
 'read_symbol':'call 2 returns alpha definition',
 'read_enclosing':'call 3 returns enclosing alpha function',
 'module_report':'call 4 syntax summary; semantic source none',
 'lsp_navigation':'call 5 no_server; no subsequent navigation result in this run',
 'lens_diagnostics':'call 6 unconfirmed; calls 16,18,20,21 confirmed one file, findings present',
 'effective_config':'call 7 config output',
 'ast_grep_search':'call 8 alpha(41) and $$$ARGS=41',
 'ast_grep_replace':'call 9 dry run preserves digest; call 10 applied changes digest',
 'ast_grep_outline':'call 11 structure lists alpha, beta, gamma',
 'symbol_search':'calls 12 and 14 return alpha matches',
 'project_report':'call 13 graph not ready; call 15 retry returns graph summary',
 'lens_diagnostic_mark':'calls 17 defer and 19 suppress succeed for captured 6133 identity',
}
for name,note in notes.items():tools[name]['observation']=note
assert byid[5]['data']['isError'] and 'no_server' in byid[5]['data']['contentText']
assert byid[13]['data']['isError'] and not byid[15]['data']['isError']
assert byid[6]['data']['confirmed']==0 and byid[16]['data']['confirmed']==1
defer=byid[17]['data'];suppress=byid[19]['data']
assert defer['input']['disposition']=='defer' and defer['shaBefore']==defer['shaAfter'] and not defer['isError']
assert suppress['input']['disposition']=='suppress' and suppress['shaBefore']!=suppress['shaAfter'] and not suppress['isError']
assert all(defer['input'][k]==suppress['input'][k] for k in ('path','line','message','rule','tool'))
assert 'typescript:6133' in byid[18]['data']['contentText']
assert 'typescript:6133' not in byid[20]['data']['contentText'] and byid[20]['data']['confirmed']==1
assert 'typescript:6133' in byid[21]['data']['contentText'] and 'typescript:2322' in byid[21]['data']['contentText'] and byid[21]['data']['confirmed']==1
restored=next(r for r in rows if r['type']=='restored');final=next(r for r in rows if r['type']=='fixture_final')
assert restored['data']['sha256']==restored['data']['expectedSha256']==final['data']['sampleSha256']==final['data']['expectedSha256']==sha(sample.read_bytes())
op=json.loads(intervention.read_text(encoding='utf8'))
kill=next(x for x in op['records'] if 'kill' in x['argv'] and '-KILL' in x['argv'])
assert kill['exit']==0 and kill['argv'][-1]=='10374'
assert rows[0]['data']['pid']==10082 and rows[0]['data']['starttime']=='443263'
assert rows[29]['at']/1000 < kill['startUnix'] < rows[30]['at']/1000
report={'classification':'INTERVENED_PARTIAL_NOT_ACCEPTED',
 'raw':{'path':str(p),'sha256':sha(b),'bytes':len(b),'rows':len(rows),'sequencesContinuous':True,'earlierSnapshotExactPrefix':True,'uniqueRunNonceSeries':True},
 'fixture':{'path':str(fixture),'sha256':sha(fixture.read_bytes()),'initialSampleSha256':sha(sample.read_bytes())},
 'session':{'pid':rows[0]['data']['pid'],'starttime':rows[0]['data']['starttime'],'trusted':rows[1]['data']['trusted'],'modelSelected':rows[2]['data']['ok']},
 'intervention':{'path':str(intervention),'sha256':sha(intervention.read_bytes()),'parentPid':10082,'childPid':10374,'action':'KILL','startUnix':kill['startUnix'],'endUnix':kill['endUnix'],'exit':kill['exit'],'afterSequence':30,'beforeSequence':31,'blockedIntervalMs':rows[30]['at']-rows[29]['at']},
 'toolCount':len(tools),'toolsWithAnyNonError':sum(t['hasNonErrorResult'] for t in tools.values()),'tools':tools,
 'mark':{'deferCall':17,'deferShaUnchanged':True,'diagnosticsAfterDeferCall':18,'rule6133PresentAfterDefer':True,'suppressCall':19,'suppressShaChanged':True,'diagnosticsAfterSuppressCall':20,'rule6133AbsentAfterSuppress':True,'restoredSeq':restored['seq'],'restoredShaMatchesOriginal':True,'diagnosticsAfterRestoreCall':21,'rule6133Reappeared':True,'rule2322Present':True,'confirmedFilesAfterRestore':1},
 'final':{'seq':final['seq'],'reportedToolCount':final['data']['toolCount'],'sampleSha256':final['data']['sampleSha256'],'independentlyPulledSampleBytes':'UNKNOWN'},
 'limitations':['Explicit child kill during same run, therefore no uninterrupted P9 pass.', 'Initial navigation failed no_server with no later navigation call.', 'No independent sample byte pull checked in this report.', 'Auxiliary diagnostic coverage incomplete, not a clean diagnostic verdict.', 'Tool-result boolean alone does not establish full capability.', 'Physical phone/tablet and final product remain unverified.', 'No evidence in this report proves the v6 short circuit was invoked.']}
out=root/'matrix/P9-FINAL-ANALYSIS.json';assert not out.exists();out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'output':str(out),'sha256':sha(out.read_bytes()),'classification':report['classification'],'tools':len(tools),'nonError':report['toolsWithAnyNonError'],'killStart':kill['startUnix'],'blockedIntervalMs':report['intervention']['blockedIntervalMs']}))
