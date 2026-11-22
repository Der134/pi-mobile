import pathlib,json,xml.etree.ElementTree as E
out=pathlib.Path(__file__).parent/'phone-case-trust-fixed'
summary=json.loads((out/'summary.json').read_text(encoding='utf8'))
p=out/'complete-chat.xml';root=E.parse(p)
vals=[n.attrib.get('text','')+' '+n.attrib.get('content-desc','') for n in root.iter('node')]
r={'run_id':summary['runId'],'state':summary['status'],'runner_terminal_state':summary['terminal']['state'],'runner_exit':summary['terminal']['instances'][0]['exitCode'],'child_marker':'W4-CHILD-OK' in (out/'output-0.log').read_text(encoding='utf8'),'parent_ack':any('background acknowledged' in x for x in vals),'parent_error':any('请求失败' in x or 'No more faux responses queued' in x for x in vals),'recorded_provider_processes':len(summary['providerProcesses']),'caveat':'Single test, fixed faux provider, no proof for other lifecycle cases.'}
(out/'result-verification.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(r,ensure_ascii=False))
if not (r['state']=='complete' and r['runner_terminal_state']=='observed' and r['runner_exit']==0 and r['child_marker'] and r['parent_ack'] and not r['parent_error'] and r['recorded_provider_processes']==2):raise SystemExit(1)
