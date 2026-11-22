# -*- coding: utf-8 -*-
"""打印 22 套主题的 num / nameZh / motif 对照（供报告与文档引用）。"""
import io
import re

s = io.open(r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart', encoding='utf-8').read()
blocks = re.split(r'\n  PiThemeSpec\(', s)[1:]
print('num | nameZh | motif | motif2')
for b in blocks:
    n = re.search(r'num:\s*(\d+)', b)
    zh = re.search(r"nameZh:\s*'([^']*)'", b)
    m = re.search(r'motif:\s*PiMotif\.(\w+)', b)
    m2 = re.search(r'motif2:\s*PiMotif\.(\w+)', b)
    if n:
        print('%2s | %-14s | %-16s | %s' % (
            n.group(1), zh.group(1) if zh else '?',
            m.group(1) if m else '-', m2.group(1) if m2 else '-'))
