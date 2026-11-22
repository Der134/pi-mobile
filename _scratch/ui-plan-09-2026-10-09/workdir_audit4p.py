# -*- coding: utf-8 -*-
"""工作区路径框复测（**4pane 1:1** 版）：在引擎栏（x 1000..1275dp）内找「与卡面不同色的宽横带」。

4pane 两侧都含 rail ⇒ 1:1 可比，且引擎栏宽度恒定（275dp）⇒ 定位比竖屏稳。
"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image
from collections import Counter

import pi
from p3cmp import p3_to_srgb

S, OFF = 2.5, 31
X0, X1 = 1000, 1275      # 引擎栏
Y0, Y1 = 250, 640        # 工作区卡所在的大致区间（避开顶部 运行时/已加载 与底部 telemetry）


def find_box(im, tag, scale=1.0, off=0):
    px = im.load()
    W, H = im.size
    x0, x1 = int(X0 * scale), min(int(X1 * scale), W - 1)
    rows = []
    for y in range(int((Y0 + off) * scale), min(int((Y1 + off) * scale), H - 1)):
        c = Counter(px[x, y] for x in range(x0, x1, max(1, int(3 * scale))))
        col, cnt = c.most_common(1)[0]
        frac = cnt / float(len(range(x0, x1, max(1, int(3 * scale)))))
        rows.append((y, col, frac))
    # 卡面底色 = 出现最多的那一种（工作区卡本身）
    card = Counter(col for _, col, f in rows if f > 0.8).most_common(1)
    card = card[0][0] if card else None
    # 框 = 与卡面不同、且均匀（frac>0.6）的横带中最长者
    bands = [(y, col, f) for y, col, f in rows if f > 0.6 and (card is None or pi.dmax(col, card) > 6)]
    if not bands:
        return None, card
    best = max(bands, key=lambda r: r[2])
    same = [y for y, col, f in bands if col == best[1]]
    return (min(same), max(same), best[1]), card


print('| 套 | 稿 卡面 | 稿 工作区框 | 稿 y | 机 卡面 | 机 工作区框 | 机 y | paneAlt | soft | 机更近 |')
print('|---|---|---|---|---|---|---|---|---|---|')
for n in list(range(5, 23)):
    sid = pi.spec(n)['id']
    ren = pi.render('%s_tablet_wide_4pane.png' % sid)
    dev = None
    for ph in ('r2fix2', 'r2fix', 'r2'):
        p = os.path.join(pi.outdir(n), ph, 'wide_4pane.png')
        if os.path.exists(p):
            dev = p3_to_srgb(p)
            break
    if ren is None or dev is None:
        print('| %02d %s | — | — | — | — | — | — | | | |' % (n, sid))
        continue
    rb, rc = find_box(ren, 'ren')
    db, dc = find_box(dev, 'dev', S, OFF)
    s = pi.spec(n)
    cands = {'paneAlt': s['paneAlt'], 'soft': s['soft'], 'card': s['card'], 'canvas': s['canvas'], 'input': s['input']}
    def near(col):
        if col is None:
            return '—'
        b = min(cands.items(), key=lambda kv: pi.dmax(col, kv[1]))
        return '%s(Δ%d)' % (b[0], pi.dmax(col, b[1]))
    print('| %02d %-13s %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
        n, sid,
        pi.hexs(rc) if rc else '—', pi.hexs(rb[2]) if rb else '—', rb[0] if rb else '—',
        pi.hexs(dc) if dc else '—', pi.hexs(db[2]) if db else '—', db[0] if db else '—',
        pi.hexs(s['paneAlt']), pi.hexs(s['soft']), near(db[2] if db else None)))
