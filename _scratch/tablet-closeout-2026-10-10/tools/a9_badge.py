# -*- coding: utf-8 -*-
"""A9：引擎栏「运行中」徽标底色 —— 22 套稿一起扫，看是否统一 = 各套强调实底。

稿坐标（`*_tablet_wide_4pane.png` 1280x854dp）：徽标中心 ≈ (1232, 34)dp。
"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image

import pi

REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
SPECS = pi.SPECS
CAND = [(1232, 34), (1230, 33), (1235, 35)]

print('| 套 | id | 稿徽标底色 | 稿 accent | Δ(稿徽标,accent) | 稿徽标≈? |')
print('|---|---|---|---|---|---|')
same = 0
tot = 0
for n in sorted(SPECS):
    sp = SPECS[n]
    p = os.path.join(REND, '%s_tablet_wide_4pane.png' % sp['id'])
    if not os.path.exists(p):
        continue
    img = Image.open(p).convert('RGB')
    vals = [pi.med(img, x, y, 4) for x, y in CAND]
    # 取三个候选里最亮/最一致的值：直接取第一个（徽标内部）
    v = vals[0]
    a = sp['accent']
    d = pi.dmax(v, a) if a else -1
    tot += 1
    if d <= 8:
        same += 1
    print('| %02d | %s | %s | %s | %s | %s |' % (
        n, sp['id'], pi.hexs(v), pi.hexs(a), d, 'HIT' if d <= 8 else 'MISS'))
print('\n稿徽标 = 该套 accent 的套数：**%d/%d**' % (same, tot))
