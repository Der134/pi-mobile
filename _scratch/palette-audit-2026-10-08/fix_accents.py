# 按官方渲染图校正 5 套主题的 accent 令牌（证据：token_vs_render.py 输出）
import io
import re

P = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'
s = io.open(P, encoding='utf-8').read()

FIX = {
    'softui': ('0xFF8B5CF6', '0xFF3B82F6'),        # 渲染主按钮 #3B82F6（蓝），原为紫
    'oled': ('0xFF00FF66', '0xFF22C55E'),          # 渲染主按钮 #22C55E，原为霓虹绿
    'swiss': ('0xFFE6261F', '0xFFE60000'),         # 渲染 #E60000 纯红
    'feature': ('0xFFF59E0B', '0xFFF2AC1C'),       # 渲染 #F2AC1C 琥珀
    'organic': ('0xFF606C38', '0xFF4A572C'),       # 渲染 #4A572C 橄榄
}

for tid, (old, new) in FIX.items():
    m = re.search(r"id:\s*'%s'.*?(?=\n\s*PiThemeSpec\(|\Z)" % tid, s, re.S)
    if not m:
        print('SKIP', tid, 'block not found')
        continue
    blk = m.group(0)
    if old not in blk:
        print('SKIP', tid, 'value %s not in block' % old)
        continue
    nblk = blk.replace('accent: %s' % old, 'accent: %s' % new, 1)
    s = s[:m.start()] + nblk + s[m.end():]
    print('FIX', tid, old, '->', new)

io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('written')
