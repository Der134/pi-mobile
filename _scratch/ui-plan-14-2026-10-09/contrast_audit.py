# -*- coding: utf-8 -*-
"""收口 D 的量化验证：浅色 codeBg 主题在 vsDark→vsLight 前后的 WCAG 对比度（正文/关键字/字符串/注释）。"""
import re

SPEC = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'
s = open(SPEC, encoding='utf-8').read()

VS_DARK = dict(keyword='569CD6', string='CE9178', fn='DCDCAA', cls='4EC9B0', num='B5CEA8', prop='9CDCFE', comment='6A9955')
VS_LIGHT = dict(keyword='0000FF', string='A31515', fn='795E26', cls='267F99', num='098658', prop='001080', comment='008000')

THEMES = ['neubrutalism', 'softui', 'feature', 'executive', 'memphis']


def lum(hexs):
    r, g, b = (int(hexs[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4  # noqa: E731
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


blocks = re.split(r'(?=PiThemeSpec\()', s)
print('| 套 | codeBg | 预设 | 关键字 | 字符串 | 注释 | 最差 |')
print('|---|---|---|---|---|---|---|')
for b in blocks:
    m = re.search(r"id: '([^']+)'", b)
    if not m or m.group(1) not in THEMES:
        continue
    tid = m.group(1)
    cb = re.search(r'codeBg: 0x([0-9A-Fa-f]{8})', b).group(1)[2:]
    for name, pal in (('vsDark(改前)', VS_DARK), ('vsLight(改后)', VS_LIGHT)):
        rs = [ratio(cb, pal[k]) for k in ('keyword', 'string', 'comment')]
        print('| %s | #%s | %s | %.2f | %.2f | %.2f | **%.2f** |'
              % (tid, cb, name, rs[0], rs[1], rs[2], min(rs)))
