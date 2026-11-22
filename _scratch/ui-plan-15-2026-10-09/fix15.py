# -*- coding: utf-8 -*-
"""15 organic 令牌修正：canvas / pane 按稿取值（稿为冷绿白，原值为暖奶油）。

证据：稿 engine canvas 两个空点均 `#F4F7F2`（spec `#FAF7F0`，Δ7 且色相相反）；
稿 4pane rail/pane/会话卡 均 `#F0F5EF`（spec `#F2EEE4`，Δ11 且色相相反）。
"""
import re

P = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'
s = open(P, encoding='utf-8').read()
blocks = re.split(r'(?=PiThemeSpec\()', s)
out, changed = [], []
for b in blocks:
    m = re.search(r"id: '([^']+)'", b)
    if m and m.group(1) == 'organic':
        b, n1 = re.subn(r'canvas: 0xFFFAF7F0,', 'canvas: 0xFFF4F7F2,', b, count=1)
        b, n2 = re.subn(r'pane: 0xFFF2EEE4,', 'pane: 0xFFF0F5EF,', b, count=1)
        changed.append('canvas' if n1 else 'canvas(未命中)')
        changed.append('pane' if n2 else 'pane(未命中)')
    out.append(b)
open(P, 'w', encoding='utf-8', newline='\n').write(''.join(out))
print('organic 已处理:', ', '.join(changed))
