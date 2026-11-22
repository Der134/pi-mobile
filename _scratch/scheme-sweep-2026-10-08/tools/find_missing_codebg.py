# -*- coding: utf-8 -*-
"""列出缺 codeBg 的主题（浅色会落到 #262624 深色兜底 ⇒ 代码块/引擎日志发黑）。"""
import io
import re

s = io.open(r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart', encoding='utf-8').read()
miss = []
for b in re.split(r'\n  PiThemeSpec\(', s)[1:]:
    mid = re.search(r"id: '([a-z0-9]+)'", b)
    mn = re.search(r'num: (\d+)', b)
    if not (mid and mn):
        continue
    dark = re.search(r'dark: (true|false)', b).group(1) == 'true'
    cb = re.search(r'codeBg: (0x[0-9A-Fa-f]{8})', b)
    if not cb:
        miss.append((int(mn.group(1)), mid.group(1), dark))
print('缺 codeBg 的套（dark=False 时会落 #262624 深色兜底）:')
for n, i, d in miss:
    print('   %02d %-14s dark=%s' % (n, i, d))
