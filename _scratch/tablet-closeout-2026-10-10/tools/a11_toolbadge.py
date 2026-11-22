# -*- coding: utf-8 -*-
"""A11：稿里「工具卡徽标」底色 —— 逐套与 accent/ok/okSoft 对照。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image

import pi

REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
print('| 套 | id | 稿徽标底 | 稿accent | Δa | 稿ok | Δok | okSoft(≈) | 判定 |')
print('|---|---|---|---|---|---|---|---|---|')
hit_acc = hit_ok = 0
tot = 0
for n in sorted(pi.SPECS):
    sp = pi.SPECS[n]
    p = os.path.join(REND, '%s_tablet_wide_4pane.png' % sp['id'])
    im = Image.open(p).convert('RGB')
    px = im.load()
    best = None
    for y in range(400, 470):
        cur = None
        cnt = 0
        start = None
        for x in range(600, 975):
            r, g, b = px[x, y]
            sat = max(r, g, b) - min(r, g, b)
            if sat > 40:
                if cur is None:
                    cur, cnt, start = (r, g, b), 1, x
                else:
                    cnt += 1
            else:
                if cur is not None and cnt >= 25 and (best is None or cnt > best[3]):
                    best = (cur, start, x - 1, cnt, y)
                cur, cnt = None, 0
        if cur is not None and cnt >= 25 and (best is None or cnt > best[3]):
            best = (cur, start, 974, cnt, y)
    if best is None:
        print('| %02d | %s | 未定位 | | | | | | |' % (n, sp['id']))
        continue
    col, x0, x1, cnt, y = best
    a, ok = sp['accent'], sp['ok']
    oks = tuple(int(c * (0.22 if sp['dark'] else 0.13) + bg * (1 - (0.22 if sp['dark'] else 0.13)))
                for c, bg in zip(ok, sp['card'] if sp['card'] else ok))
    da = pi.dmax(col, a) if a else -1
    dok = pi.dmax(col, ok) if ok else -1
    tot += 1
    verdict = 'accent' if da <= 10 else ('ok' if dok <= 10 else '其他')
    if da <= 10:
        hit_acc += 1
    if dok <= 10:
        hit_ok += 1
    print('| %02d | %s | %s | %s | %s | %s | %s | %s | %s |' % (
        n, sp['id'], pi.hexs(col), pi.hexs(a), da, pi.hexs(ok), dok, pi.hexs(oks),
        '%s (x %d..%d, y %d, len %d)' % (verdict, x0, x1, y, cnt)))
print('\n稿徽标 = accent 的套数 **%d/%d**；= ok 的 **%d/%d**' % (hit_acc, tot, hit_ok, tot))
