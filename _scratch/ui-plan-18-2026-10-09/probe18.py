# -*- coding: utf-8 -*-
"""18 aurora：4pane 平坦区（1:1）+ 引擎页按色定位（codeBg 日志块 / paneAlt 工作区框 / soft 遥测格）。"""
import os
import sys
from collections import Counter

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image

import pi
from p3cmp import p3_to_srgb

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-18-2026-10-09'
os.makedirs(OUT, exist_ok=True)
base = pi.outdir(18)
ren4 = pi.render('aurora_tablet_wide_4pane.png')
dev4 = p3_to_srgb(os.path.join(base, 'r2fix', 'wide_4pane.png'))
d = p3_to_srgb(os.path.join(base, 'r2fix', 'wide_engine_top.png'))
col = d.crop((251, 78, 3140, d.size[1]))
norm = col.resize((1280, int(col.height * 1280 / col.width)), Image.LANCZOS)
norm.save(os.path.join(OUT, 'devE_norm.png'))
renE = Image.open(os.path.join(r'F:\workspace\pi-mobile\UI-Design-Gemini\renders',
                               'aurora_tablet_wide_engine.png')).convert('RGB')


def dom(img, x1, x2, y1, y2, k=1.0, off=0):
    px = img.load()
    c = Counter(px[int(x), int(y)] for x in range(int(x1 * k), int(x2 * k), 2)
                for y in range(int((y1 + off) * k), int((y2 + off) * k), 2))
    return c.most_common(1)[0][0] if c else None


print('### 4pane 1:1')
print('| 元素 | 稿 | 机 | Δ |')
print('|---|---|---|---|')
for lb, (x1, x2, y1, y2) in (('rail 底', (20, 60, 400, 460)), ('会话栏 pane', (150, 250, 600, 650)),
                             ('页头底', (700, 760, 50, 70)), ('输入 pill', (470, 900, 758, 772)),
                             ('模型键底', (395, 430, 55, 68)), ('引擎栏页头', (1030, 1250, 120, 140))):
    a = dom(ren4, x1, x2, y1, y2)
    b = dom(dev4, x1, x2, y1, y2, 2.5, 31)
    print('| %s | %s | %s | %s |' % (lb, pi.hexs(a), pi.hexs(b), pi.dmax(a, b) if a and b else '—'))


def bc(img, t, tol=6, mf=0.25, x0=100, x1=1100):
    px = img.load()
    W, H = img.size
    rng = list(range(x0, min(x1, W), 4))
    hits = []
    for y in range(H):
        n = sum(1 for x in rng if pi.dmax(px[x, y], t) <= tol)
        if n > len(rng) * mf:
            hits.append(y)
    return (hits[0], hits[-1], len(hits)) if hits else None


print('### 引擎页按色定位（目标 = 令牌值）')
for lb, t in (('日志块 codeBg #070B18', (0x07, 0x0B, 0x18)),
              ('工作区框 paneAlt #0D1426', (0x0D, 0x14, 0x26)),
              ('卡 card #0F172A', (0x0F, 0x17, 0x2A))):
    print('  %-24s 稿 %s | 机 %s' % (lb, bc(renE, t), bc(norm, t)))
