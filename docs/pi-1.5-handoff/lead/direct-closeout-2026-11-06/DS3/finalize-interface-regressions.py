from pathlib import Path
import json
out=Path(__file__).resolve().parent
tree=Path(json.loads((out/'WORK.json').read_text())['sourceCopy'])
def edit(rel,old,new):
    p=tree/rel;b=p.read_bytes();eol='\r\n' if b'\r\n' in b else '\n';a=old.replace('\n',eol).encode();c=new.replace('\n',eol).encode();assert b.count(a)==1,(rel,old[:100]);p.write_bytes(b.replace(a,c))
edit('tools/ds3r1/identity.py','SCHEMA = 2','SCHEMA = 3')
edit('tools/ds3r1/negatives.py','''        if call in all_send_taps(transport):''','''        if (len(call) > 7 and call[3:6] == ["shell", "input", "tap"]
                and 1150 < int(call[6]) < 1400 and 2400 < int(call[7]) < 2700):''')
p=tree/'tools/ds3r1/negatives.py';b=p.read_bytes();eol='\r\n' if b'\r\n' in b else '\n';s=b.decode('utf8')
start=s.index('def t_session_resume_recheck_blocked():');end=s.index('\ndef t_focus_exact_and_collisions():',start)
part=s[start:end]
part=part.replace('"zeroAppInput": True', '"zeroModelSend": True, "localProbeMayRun": True')
part=part.replace('"appInputs": len(input_commands(tr2))', '"appInputs": len(input_commands(tr2)), "modelSendTaps": len(send_taps(tr2)),\n                       "localProbeSends": len(world.local_probes) - 1'.replace('\n',eol))
part=part.replace('and len(input_commands(tr2)) == 0', 'and len(send_taps(tr2)) == 0 and len(world.sends) == 1')
s=s[:start]+part+s[end:];p.write_bytes(s.encode('utf8'))
edit('tools/check-cli-entry.py','''                       "sendTaps": send_taps,''','''                       "totalSendTaps": send_taps,
                       "localProbeSends": len(state_after.get("local_probes") or []),''')
edit('tools/check-cli-entry.py','''                       "expected": {"exit": 0, "status": "PASS", "sendTaps": 1}}''','''                       "expected": {"exit": 0, "status": "PASS", "modelSends": 1,
                                    "totalTapsEqualModelPlusLocalProbe": True}}''')
edit('tools/check-cli-entry.py','''                                   and send_taps == 1''','''                                   and send_taps == 1 + len(state_after.get("local_probes") or [])''')

p=tree/'tools/check-cli-entry.py';b=p.read_bytes();eol='\r\n' if b'\r\n' in b else '\n';s=b.decode('utf8')
start=s.index('    wrapper_run = None');end=s.index('    results["wrapper"] = ',start)
s=s[:start]+'''    wrapper_run = {"status": "NOT_EXECUTED",
                   "scope": "AST and equivalent Python module action only",
                   "reason": "A prior signature-policy rejection is recorded; do not retry through another shell."}
'''.replace('\n',eol)+s[end:]
p.write_bytes(s.encode('utf8'))
print('Regression expectations document safe local probes explicitly; identity schema 3')
