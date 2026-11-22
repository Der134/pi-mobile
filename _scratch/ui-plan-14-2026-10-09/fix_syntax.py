# -*- coding: utf-8 -*-
"""收口 D：浅色 codeBg 主题补 `syntax: vsLight`（04/08/11/13 走默认 vsDark；16 显式 vsDark）。

判据：仓库既有约定 —— 05 exaggerated(`#F1F1F1`) 与 12 story(`#F5F0E6`) 这两套浅色 codeBg **已经**是
`vsLight`，而 04/08/11/13/16 同样浅色却仍是 `vsDark`（= 浅底浅字）。本脚本按同一约定补齐。
"""
import re

P = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'
s = open(P, encoding='utf-8').read()
TARGETS = {'neubrutalism', 'softui', 'feature', 'executive', 'memphis'}
blocks = re.split(r'(?=PiThemeSpec\()', s)
out, changed = [], []
for b in blocks:
    m = re.search(r"id: '([^']+)'", b)
    if m and m.group(1) in TARGETS:
        tid = m.group(1)
        if re.search(r'syntax: PiSyntaxPreset\.\w+,', b):
            b = re.sub(r'syntax: PiSyntaxPreset\.\w+,', 'syntax: PiSyntaxPreset.vsLight,', b, count=1)
            changed.append(tid + '(替换)')
        else:
            b, n = re.subn(r'(codeBg: 0x[0-9A-Fa-f]{8},\n)', r'\1    syntax: PiSyntaxPreset.vsLight,\n', b, count=1)
            changed.append(tid + ('(新增)' if n else '(未找到锚点!)'))
    out.append(b)
open(P, 'w', encoding='utf-8', newline='\n').write(''.join(out))
print('已处理:', ', '.join(changed) if changed else '无')
