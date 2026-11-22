# 回退 feature 主题令牌（保留对比度门槛；渲染图琥珀差 7% 登记为已知偏差）
import io
import re

P = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'
s = io.open(P, encoding='utf-8').read()
m = re.search(r"id:\s*'feature'.*?(?=\n\s*PiThemeSpec\(|\Z)", s, re.S)
if not m:
    print('feature block not found')
    raise SystemExit(1)
blk = m.group(0)
nb = blk.replace('accent: 0xFFF2AC1C', 'accent: 0xFFF59E0B')
nb = re.sub(r'accentContrast:\s*0x[0-9A-Fa-f]{8}', 'accentContrast: 0xFFFFFFFF', nb, count=1)
s = s[:m.start()] + nb + s[m.end():]
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('reverted feature: accent=0xFFF59E0B accentContrast=0xFFFFFFFF')
