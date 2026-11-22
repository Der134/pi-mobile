# -*- coding: utf-8 -*-
"""工作区路径框「逐套复测」：在**竖屏稿**与**真机竖屏（内容列归一化）**里各自定位该框，取色比对。

定位法（不依赖 OCR）：该框是「卡内一条**宽而均匀**的横带」，宽度占卡内宽 >55%，
且颜色不同于其上方 12dp 处的卡面底色。
"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image
from collections import Counter

import pi
from p3cmp import p3_to_srgb

S = 2.5
COL = (251, 2075)      # 竖屏内容列（px）
TOP = 115              # 状态栏（px）


def norm_device(path):
    im = p3_to_srgb(path)
    col = im.crop((COL[0], TOP, COL[1], im.size[1]))
    return col.resize((854, int(col.height * 854 / col.width)), Image.LANCZOS)


def find_box(im, tag):
    """返回 (y0, y1, color) —— 卡内最宽的均匀横带，**只在页面下部 52%–88% 区**找
    （工作区卡的位置；避免误抓顶部搜索框）。"""
    px = im.load()
    x0, x1 = 20, min(834, im.size[0] - 1)
    H = im.size[1]
    ya, yb = int(H * 0.52), int(H * 0.88)
    rows = []
    for y in range(ya, yb):
        c = Counter(px[x, y] for x in range(x0, x1, 3))
        col, cnt = c.most_common(1)[0]
        frac = cnt / float(len(range(x0, x1, 3)))
        if frac > 0.55:
            rows.append((y, col, frac, cnt))
    if not rows:
        return None
    best = max(rows, key=lambda r: r[3])
    y0 = y1 = best[0]
    for y, col, frac, cnt in rows:
        if col == best[1] and abs(y - best[0]) < 60:
            y0, y1 = min(y0, y), max(y1, y)
    return y0, y1, best[1]


print('| 套 | 稿 工作区框 | 稿 y | 机 工作区框 | 机 y | paneAlt | soft | 机更近 | 稿更近 |')
print('|---|---|---|---|---|---|---|---|---|')
for n in list(range(5, 23)):
    sid = pi.spec(n)['id']
    ren = pi.render('%s_tablet_portrait.png' % sid)
    devp = os.path.join(pi.outdir(n), 'r2fix2', 'portrait_top.png')
    if devp and not os.path.exists(devp):
        devp = os.path.join(pi.outdir(n), 'r2fix', 'portrait_top.png')
    if devp and not os.path.exists(devp):
        devp = os.path.join(pi.outdir(n), 'r2', 'portrait_top.png')
    if ren is None or not os.path.exists(devp):
        print('| %02d %s | — | — | — | — | | | | |' % (n, sid))
        continue
    rb = find_box(ren, 'ren')
    db = find_box(norm_device(devp), 'dev')
    s = pi.spec(n)
    def near(col, tag2):
        if col is None:
            return '—'
        cands = {'paneAlt': s['paneAlt'], 'soft': s['soft'], 'card': s['card'], 'canvas': s['canvas'], 'input': s['input']}
        best = min(cands.items(), key=lambda kv: pi.dmax(col, kv[1]))
        return '%s(Δ%d)' % (best[0], pi.dmax(col, best[1]))
    print('| %02d %-13s %s | %s | %s | %s | %s | %s | %s | %s |' % (
        n, sid,
        pi.hexs(rb[2]) if rb else '—', rb[0] if rb else '—',
        pi.hexs(db[2]) if db else '—', db[0] if db else '—',
        pi.hexs(s['paneAlt']), pi.hexs(s['soft']),
        near(db[2] if db else None, 'dev'), near(rb[2] if rb else None, 'ren')))
