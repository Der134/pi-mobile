import pathlib,ast
p=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3-R2\local-continuation')
s=(p/'phone_probe_retry.py').read_text(encoding='utf8')
s=s.replace("DEV=OUT/'phone-case-retry'; DEV.mkdir(exist_ok=False)","DEV=OUT/'phone-case-3'; DEV.mkdir(exist_ok=False)")
old=""" guard();call(['shell','input','text','probe'])
 tap('发送')
"""
new=""" guard();call(['shell','input','text','probe'])
 # iFlytek keeps Latin input in its composing bar until a delimiter commits it.
 # Verify focus/tree before sending a space; then verify actual EditText contents.
 nodes=ui('before-ime-commit')
 focused=[n for n in nodes if n.attrib.get('class')=='android.widget.EditText' and n.attrib.get('focused')=='true']
 if len(focused)!=1:raise RuntimeError('composer not uniquely focused')
 guard();call(['shell','input','keyevent','62'])
 nodes=ui('after-ime-commit')
 edits=[n for n in nodes if n.attrib.get('class')=='android.widget.EditText']
 if len(edits)!=1 or 'probe' not in edits[0].attrib.get('text',''):raise RuntimeError('IME did not commit probe')
 tap('发送')
"""
assert s.count(old)==1
s=s.replace(old,new)
ast.parse(s)
(p/'phone_probe_attempt3.py').write_text(s,encoding='utf8')
print('attempt3 syntax OK')
