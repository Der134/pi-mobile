import pathlib
out=pathlib.Path(__file__).parent
s=(out/'phone_probe_diagnostic.py').read_text(encoding='utf8')
s=s.replace("DEV=OUT/'phone-case-diagnostic'; DEV.mkdir(exist_ok=False)","DEV=OUT/'phone-case-ime-fixed'; DEV.mkdir(exist_ok=False)")
old="if len(edits)!=1 or 'probe' not in edits[0].attrib.get('text',''):raise RuntimeError('IME did not commit probe')"
new="""if len(edits)!=1:raise RuntimeError('composer not unique after IME commit')
 committed=edits[0].attrib.get('text','').strip()
 # The controlled provider response is independent of prompt text. Accept only
 # the exact Latin probe or the observed iFlytek conversion; record what was sent.
 if committed not in ('probe','飘柔倍'):raise RuntimeError('unexpected committed test prompt '+repr(committed))
 (DEV/'committed-prompt.txt').write_text(committed,encoding='utf8')"""
if old not in s:raise RuntimeError('expected guard missing')
s=s.replace(old,new)
(out/'phone_probe_ime_fixed.py').write_text(s,encoding='utf8')
print('generated; retains exact prompt guard and failure diagnostics')
