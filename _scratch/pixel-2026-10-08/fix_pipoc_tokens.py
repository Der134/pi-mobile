# 把 PiPoC 规格的 accent / accentSoft 校到渲染图实测值
import io
import re

P = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'
s = io.open(P, encoding='utf-8').read()

m = re.search(r"id:\s*'pipoc'.*?(?=\n\s*PiThemeSpec\(|\Z)", s, re.S)
if not m:
    print('NOT FOUND: pipoc block')
    raise SystemExit(1)

blk = m.group(0)
print('--- 改前 ---')
for line in blk.split('\n'):
    if re.search(r'\b(accent|accentSoft):', line):
        print(line.strip())

new = re.sub(r"accent:\s*0x[0-9A-Fa-f]{8}", 'accent: 0xFFD87254', blk, count=1)
new = re.sub(r"accentSoft:\s*0x[0-9A-Fa-f]{8}", 'accentSoft: 0xFFF6E4DE', new, count=1)
if new == blk:
    print('NO CHANGE（字段名未匹配，请按上面实际字段名调整）')
    raise SystemExit(2)

s = s[:m.start()] + new + s[m.end():]
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)

print('--- 改后 ---')
for line in new.split('\n'):
    if re.search(r'\b(accent|accentSoft):', line):
        print(line.strip())
