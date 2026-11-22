# -*- coding: utf-8 -*-
"""20 skeuomorphic：4pane 多点中位（稿 vs 机）+ 引擎页最近令牌分类 + codeBg(#000000) 段检查。"""
import os
import statistics
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image

import pi
from p3cmp import p3_to_srgb

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-20-2026-10-09'
os.makedirs(OUT, exist_ok=True)
base = pi.outdir(20)
REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
ren4 = Image.open(os.path.join(REND, 'skeuomorphic_tablet_wide_4pane.png')).convert('RGB')
dev4 = p3_to_srgb(os.path.join(base, 'r2fix', 'wide_4pane.png'))
d = p3_to_srgb(os.path.join(base, 'r2fix', 'wide_engine_top.png'))
col = d.crop((251, 78, 3140, d.size[1]))
norm = col.resize((1280, int(col.height * 1280 / col.width)), Image.LANCZOS)
norm.save(os.path.join(OUT, 'devE_norm.png'))
renE = Image.open(os.path.join(REND, 'skeuomorphic_tablet_wide_engine.png')).convert('RGB')


def med(img, boxes, k=1.0, off=0):
    px = img.load()
    W, H = img.size
    vals = []
    for (x1, x2, y1, y2) in boxes:
        for x in range(int(x1 * k), min(int(x2 * k), W - 1), 3):
            for y in range(int((y1 + off) * k), min(int((y2 + off) * k), H - 1), 3):
                vals.append(px[x, y][:3])
    return tuple(int(statistics.median([v[i] for v in vals])) for i in range(3)) if vals else None


print('### 4pane 多点中位（各 3 框）')
print('| 元素 | 稿 | 机 | Δ |')
print('|---|---|---|---|')
groups = {
    'rail 底': [(20, 60, y, y + 50) for y in (200, 400, 600)],
    '会话栏 pane': [(150, 330, y, y + 50) for y in (560, 640, 760)],
    '页头底': [(600, 900, 40, 60)] * 3,
    '输入 pill': [(470, 900, 758, 772)] * 3,
    '模型键底': [(395, 430, 55, 68)] * 3,
    '引擎栏页头': [(1030, 1250, 120, 140)] * 3,
}
for lb, boxes in groups.items():
    a = med(ren4, boxes)
    b = med(dev4, boxes, 2.5, 31)
    print('| %s | %s | %s | %s |' % (lb, pi.hexs(a), pi.hexs(b), pi.dmax(a, b) if a and b else '—'))

sp = pi.spec(20)
print('spec:', {k: pi.hexs(sp[k]) for k in ('canvas', 'pane', 'card', 'paneAlt', 'soft')})
print()


def by_color(img, t, tol=6, mf=0.3, x0=100, x1=1100):
    px = img.load()
    W, H = img.size
    rng = list(range(x0, min(x1, W), 4))
    hits = []
    for y in range(H):
        n = sum(1 for x in rng if pi.dmax(px[x, y], t) <= tol)
        if n > len(rng) * mf:
            hits.append(y)
    return (hits[0], hits[-1], len(hits)) if hits else None


print('引擎页按色定位：codeBg #000000 稿 %s | 机 %s' % (by_color(renE, (0, 0, 0)), by_color(norm, (0, 0, 0))))

