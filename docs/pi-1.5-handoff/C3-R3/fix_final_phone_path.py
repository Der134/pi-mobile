import pathlib
p=pathlib.Path(__file__).parent/'final-ui'/'phone_c1_final_success.py'
s=p.read_text(encoding='utf8')
a=s.index('OUT=pathlib.Path(');b=s.index('\nimport tempfile',a)
s=s[:a]+'OUT=pathlib.Path(__file__).resolve().parent'+s[b:]
p.write_text(s,encoding='utf8')
