import pathlib
p=pathlib.Path(__file__).parent/'phone_c1_scroll.py'
s=p.read_text(encoding='utf8')
old="r'"+chr(92)*2+"d+'"
new="r'"+chr(92)+"d+'"
if old not in s:raise RuntimeError('expected regex missing')
p.write_text(s.replace(old,new),encoding='utf8')
