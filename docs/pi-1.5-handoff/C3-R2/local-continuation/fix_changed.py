import pathlib
p=pathlib.Path(__file__).parent/'CHANGED_FILES.md'
s=p.read_text(encoding='utf8').replace(chr(92)+'n','\n').replace('完整验收仍缺手机/平板委派与生命周期','完整验收仍缺其他手机委派及生命周期、平板委派')
p.write_text(s,encoding='utf8')
