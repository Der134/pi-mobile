# -*- coding: utf-8 -*-
"""分区色差（**P3 纠正后**）：python region_metrics.py <NN> [phase] [off_land] [off_port]

比 cmp.py 多两件事：① 真机图先 P3→sRGB；② 用**固定偏移**（状态栏）而不是地标/互相关
（engine/portrait 两类稿不含 rail ⇒ 地标必然失败）。
"""
import os
import sys

from PIL import Image

import pi
from p3cmp import p3_to_srgb

N = int(sys.argv[1])
PHASE = sys.argv[2] if len(sys.argv) > 2 else 'r2fix'
D = os.path.join(pi.outdir(N), PHASE)
S = pi.SCALE
KINDS = {'4pane': ('tablet_wide_4pane', 31), 'engine': ('tablet_wide_engine', 27),
         'portrait': ('tablet_portrait', 46)}
COLS, ROWS = 6, 4


def med(im, box):
    sub = im.crop(box)
    px = sub.load()
    cx, cy = sub.width // 2, sub.height // 2
    r = max(2, min(sub.width, sub.height) // 6)
    vals = [px[x, y] for x in range(max(0, cx - r), min(sub.width, cx + r + 1))
            for y in range(max(0, cy - r), min(sub.height, cy + r + 1))]
    vals.sort()
    return vals[len(vals) // 2]


for kind, (rid, off) in KINDS.items():
    ren = pi.render('%s_%s.png' % (pi.spec(N)['id'], rid))
    devp = os.path.join(D, {'4pane': 'wide_4pane', 'engine': 'wide_engine',
                            'portrait': 'portrait'}[kind] + '.png')
    if ren is None or not os.path.exists(devp):
        print('!! %s 缺图' % kind)
        continue
    dev = p3_to_srgb(devp)
    W, H = ren.size
    crop = dev.crop((0, int(off * S), int(W * S), int(off * S) + int(H * S))).resize((W, H), Image.LANCZOS)
    rows = []
    for j in range(ROWS):
        for i in range(COLS):
            box = (i * W // COLS, j * H // ROWS, (i + 1) * W // COLS, (j + 1) * H // ROWS)
            a, b = med(ren, box), med(crop, box)
            dd = pi.dmax(a, b)
            rows.append((dd, i, j, box, a, b))
    rows.sort(reverse=True)
    print('\n### %s（%s，off=%d，真机 P3→sRGB）最差 8 区' % (kind, rid, off))
    print('| Δ | 区 | 稿 | 真机 |')
    print('|---|---|---|---|')
    for dd, i, j, box, a, b in rows[:8]:
        print('| %d | #%d%d %s | %s | %s |' % (dd, j, i, box, pi.hexs(a), pi.hexs(b)))
