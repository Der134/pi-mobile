# -*- coding: utf-8 -*-
"""A7：22 暗变体「稿内色块 → 真机同位置取色」全自动元素表（定位稿的平坦色块 → 机同框取中位）。

方法：在稿的目标区域统计颜色 → 对占比 >0.4% 的色求 bbox（外接矩形）→ 机同 bbox 取中位色。
"""
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image

import pi
import tp
from p3cmp import p3_to_srgb

REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
S, OFF = 2.5, 31
ren = Image.open(os.path.join(REND, 'pipog_tablet_wide_4pane.png')).convert('RGB')
dev = p3_to_srgb(os.path.join(tp.SHOTS, 'L22_dark_4pane.png'))


def blocks(img, x0, x1, y0, y1, min_share=0.004, tol=2):
    """把区域按颜色聚类（tol）→ 返回 [(hex, share, bbox, count)]。"""
    px = img.load()
    c = Counter()
    pos = defaultdict(list)
    n = 0
    for x in range(x0, x1):
        for y in range(y0, y1):
            v = px[x, y][:3]
            c[v] += 1
            pos[v].append((x, y))
            n += 1
    out = []
    for v, cnt in c.most_common():
        if cnt / n < min_share:
            break
        xs = [p[0] for p in pos[v]]
        ys = [p[1] for p in pos[v]]
        out.append((pi.hexs(v), cnt / n, (min(xs), min(ys), max(xs), max(ys)), cnt))
    return out


def dev_med(box):
    x1, y1, x2, y2 = box
    px = dev.load()
    vals = []
    for x in range(int(x1 * S), int(x2 * S) + 1, 2):
        for y in range(int((y1 + OFF) * S), int((y2 + OFF) * S) + 1, 2):
            vals.append(px[x, y][:3])
    vals.sort()
    return vals[len(vals) // 2] if vals else None


REGIONS = {
    '聊天页头行（y 30..90dp）': (340, 975, 30, 90),
    '会话栏页头（x 76..340, y 30..90dp）': (76, 340, 30, 90),
    '引擎栏页头（x 975..1280, y 30..90dp）': (975, 1280, 30, 90),
}
for label, (x0, x1, y0, y1) in REGIONS.items():
    print('### %s' % label)
    print('| 稿色 | 占比 | 稿 bbox(dp) | 机同框中位 | Δ |')
    print('|---|---|---|---|---|')
    for hx, share, bb, cnt in blocks(ren, x0, x1, y0, y1)[:10]:
        dm = dev_med(bb)
        d = pi.dmax(tuple(int(hx[i:i + 2], 16) for i in (1, 3, 5)), dm)
        print('| %s | %.3f | %s | %s | %s |' % (hx, share, bb, pi.hexs(dm), d))
    print()
