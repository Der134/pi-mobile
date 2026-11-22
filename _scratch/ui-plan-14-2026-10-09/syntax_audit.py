# -*- coding: utf-8 -*-
"""列出各套 codeBg 与 syntax 预设（判断浅色 codeBg 主题是否误用深色语法预设）。"""
import re

P = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'
s = open(P, encoding='utf-8').read()
blocks = re.split(r'PiThemeSpec\(', s)
print('| 套 | codeBg | syntax |')
print('|---|---|---|')
for b in blocks[1:]:
    m = re.search(r"id: '([^']+)'", b)
    cb = re.search(r'codeBg: 0x([0-9A-Fa-f]{8})', b)
    syn = re.search(r'syntax: PiSyntaxPreset\.(\w+)', b)
    if m and cb:
        print('| %s | #%s | %s |' % (m.group(1), cb.group(1)[2:], syn.group(1) if syn else '(默认)'))
