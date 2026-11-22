# -*- coding: utf-8 -*-
"""18 aurora 定案：竖屏按色定位（codeBg/paneAlt）+ rail/pane 多点渐变采样（取中位）。"""
import os
import statistics
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image

import pi
from p3cmp import p3_to_srgb

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-18-2026-10-09'
base = pi.outdir(18)
REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'

# --- 竖屏（内容列归一化到 854）---
d = p3_to_srgb(os.path.join(base, 'r2fix', 'portrait_top.png'))
col = d.crop((251, 115, 2075, d.size[1]))
pn = col.resize((854, int(col.height * 854 / col.width)), Image.LANCZOS)
renP = Image.open(os.path.join(REND, 'aurora_tablet_portrait.png')).convert('RGB')


def bc(img, t, tol=4, mf=0.4, x0=100, x1=760):
    px = img.load()
    W, H = img.size
    rng = list(range(x0, min(x1, W), 4))
    hits = []
    for y in range(H):
        n = sum(1 for x in rng if pi.dmax(px[x, y], t) <= tol)
        if n > len(rng) * mf:
            hits.append(y)
    return (hits[0], hits[-1], len(hits)) if hits else None


print('竖屏按色定位（tol=4, frac>0.4）')
for lb, t in (('日志块 codeBg #070B18', (0x07, 0x0B, 0x18)),
              ('工作区框 paneAlt #0D1426', (0x0D, 0x14, 0x26)),
              ('卡 card #0F172A', (0x0F, 0x17, 0x2A))):
    print('  %-24s 稿 %s | 机 %s' % (lb, bc(renP, t), bc(pn, t)))

# --- rail / pane 多点采样（中位）---
ren4 = Image.open(os.path.join(REND, 'aurora_tablet_wide_4pane.png')).convert('RGB')
dev4 = p3_to_srgb(os.path.join(base, 'r2fix', 'wide_4pane.png'))


def med(img, boxes, k=1.0, off=0):
    px = img.load()
    vals = []
    for (x1, x2, y1, y2) in boxes:
        for x in range(int(x1 * k), int(x2 * k), 3):
            for y in range(int((y1 + off) * k), int((y2 + off) * k), 3):
                vals.append(px[x, y][:3])
    if not vals:
        return None
    return tuple(int(statistics.median([v[i] for v in vals])) for i in range(3))


RAIL = [(20, 60, 200, 260), (20, 60, 400, 460), (20, 60, 600, 660)]
PANE = [(150, 330, 560, 620), (150, 330, 640, 700), (150, 330, 760, 820)]
HDR = [(700, 900, 40, 60), (600, 700, 40, 60)]
print()
print('多点中位（rail / 会话栏 pane / 页头）')
for lb, boxes in (('rail', RAIL), ('会话栏 pane', PANE), ('页头', HDR)):
    a = med(ren4, boxes)
    b = med(dev4, boxes, 2.5, 31)
    print('  %-12s 稿 %s | 机 %s | Δ %s' % (lb, pi.hexs(a), pi.hexs(b), pi.dmax(a, b) if a and b else '—'))
