import json,sys
from pathlib import Path
p=Path(__file__).resolve().parent
def read(name):return json.loads((p/name).read_text(encoding='utf8'))
raw=read('host-lens-raw.json')
mark=read('host-mark-lens-raw.json')
events=[json.loads(x) for x in (p/'host-mark-mark-events.jsonl').read_text(encoding='utf8').splitlines()]
def calls(doc,name):return [x['obj'] for x in doc['transcript'] if x['obj'].get('type')=='tool_execution_end' and x['obj'].get('toolName')==name]
diags=calls(raw,'lens_diagnostics')
marks=[x['data'] for x in events if x['type']=='mark-result']
rest=[x['data'] for x in events if x['type']=='fixture-restored']
tests={
 'host_process_exit':raw.get('exit',{}).get('code')==0,
 'host_definition':any(not x['isError'] and x['result'].get('details',{}).get('resultCount')==1 for x in calls(raw,'lsp_navigation')),
 'two_confirmed_diagnostics':len(diags)==2 and all(not x['isError'] and x['result']['details'].get('lspFilesConfirmed')==1 and '[typescript:2322]' in str(x['result'].get('content')) for x in diags),
 'tree_sitter_symbol':any(not x['isError'] and x['result'].get('details',{}).get('found') is True for x in calls(raw,'read_symbol')),
 'tree_sitter_module':any(not x['isError'] and x['result'].get('details',{}).get('available') is True for x in calls(raw,'module_report')),
 'mark_process_exit':mark.get('exit',{}).get('code')==0,
 'defer_and_suppress':len(marks)==2 and [x['event']['input']['disposition'] for x in marks]==['defer','suppress'] and all(not x['event']['isError'] for x in marks),
 'suppress_wrote_expected_rule':len(marks)==2 and '// pi-lens-ignore: 2322' not in marks[0]['sample'] and '// pi-lens-ignore: 2322' in marks[1]['sample'],
 'fixture_restored':len(rest)==1 and rest[0]['restored'] is True and rest[0]['submitted'] is True,
}
result={'scope':'Windows host only; confirmed diagnostics include partial auxiliary coverage; no Android claims','checks':tests,'all_pass':all(tests.values())}
(p/'host-evidence-verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print(json.dumps(result,indent=2));sys.exit(0 if result['all_pass'] else 1)
