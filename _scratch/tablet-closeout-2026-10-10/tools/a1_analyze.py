# -*- coding: utf-8 -*-
"""A1：19/20 页头底 3 框中位 + 22 暗变体全元素表（稿 vs 真机，P3→sRGB 后比色）。"""
import os
import statistics
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from collections import Counter

from PIL import Image

import pi
import tp
from p3cmp import p3_to_srgb

REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
S, OFF = 2.5, 31
SH = tp.SHOTS
SPECS = {'19': 'brutalism', '20': 'skeuomorphic', '21': 'pipoc', '22': 'pipog'}


def med(img, boxes, k=1.0, off=0):
    px = img.load()
    W, H = img.size
    vals = []
    for (x1, x2, y1, y2) in boxes:
        for x in range(int(x1 * k), min(int(x2 * k), W - 1), 3):
            for y in range(int((y1 + off) * k), min(int((y2 + off) * k), H - 1), 3):
                vals.append(px[x, y][:3])
    if not vals:
        return None
    return tuple(int(statistics.median([v[i] for v in vals])) for i in range(3))


def band(img, x0, x1, y0, y1, k=1.0, off=0, step=3, topn=6):
    """横带取色：返回 (中位, [(色,占比)…])（真机坐标 = 稿 dp × k + off）。"""
    px = img.load()
    W, H = img.size
    c = Counter()
    vals = []
    for x in range(int(x0 * k), min(int(x1 * k), W - 1), step):
        for y in range(int((y0 + off) * k), min(int((y1 + off) * k), H - 1), step):
            v = px[x, y][:3]
            vals.append(v)
            c[v] += 1
    tot = sum(c.values()) or 1
    m = tuple(int(statistics.median([v[i] for v in vals])) for i in range(3)) if vals else None
    return m, [(k2, round(v / tot, 3)) for k2, v in c.most_common(topn)]


def load(n, tag):
    return p3_to_srgb(os.path.join(SH, 'L%02d_%s_4pane.png' % (n, tag)))


print('# A1 19/20 页头底 · 22 暗变体（v1.2.13，P3→sRGB）\n')

print('## 1) 19 / 20「页头底」：3 空框中位 + 横带众数（判定单框假采样）\n')
print('| 套 | 来源 | 3 框中位 | 横带中位 | 横带众数（占比） |')
print('|---|---|---|---|---|')
HB = [(500, 700), (750, 950), (1000, 1200)]
for n in (19, 20):
    rid = SPECS['%02d' % n]
    ren = Image.open(os.path.join(REND, '%s_tablet_wide_4pane.png' % rid)).convert('RGB')
    dev = load(n, 'fixed')
    boxes = [(a, b, 30, 55) for a, b in HB]
    rm, rc = band(ren, 500, 1200, 30, 55)
    dm, dc = band(dev, 500, 1200, 30, 55, S, OFF)
    print('| %02d | 稿 | %s | %s | %s |' % (n, pi.hexs(med(ren, boxes)), pi.hexs(rm),
                                            ', '.join('%s×%s' % (pi.hexs(k2), v) for k2, v in rc[:3])))
    print('| %02d | 机 | %s | %s | %s |' % (n, pi.hexs(med(dev, boxes, S, OFF)), pi.hexs(dm),
                                            ', '.join('%s×%s' % (pi.hexs(k2), v) for k2, v in dc[:3])))
print()

print('## 2) 22 pipog 暗变体：全元素多点中位（稿=暗稿 pipog_tablet_wide_4pane）\n')
groups = {
    'rail 底': [(20, 60, y, y + 50) for y in (200, 400, 600)],
    '会话栏 pane': [(150, 330, y, y + 50) for y in (560, 640, 760)],
    '页头底': [(600, 900, 40, 60)] * 3,
    '输入 pill': [(470, 900, 758, 772)] * 3,
    '模型键底': [(395, 430, 55, 68)] * 3,
    '引擎栏页头': [(1030, 1250, 120, 140)] * 3,
}
ren = Image.open(os.path.join(REND, 'pipog_tablet_wide_4pane.png')).convert('RGB')
dev = load(22, 'dark')
print('| 元素 | 稿 | 机 | Δ |')
print('|---|---|---|---|')
worst = 0
for lb, boxes in groups.items():
    a, b = med(ren, boxes), med(dev, boxes, S, OFF)
    d = pi.dmax(a, b) if a and b else -1
    worst = max(worst, d)
    print('| %s | %s | %s | %s |' % (lb, pi.hexs(a), pi.hexs(b), d))
print('\n22 暗变体最大 Δ = **%s**（判据 ≤10 同色）' % worst)
print('spec 暗值:', {k: pi.hexs(pi.spec(22)[k]) for k in ('canvas', 'pane', 'card', 'paneAlt')})
print()

print('## 3) 21 亮变体对照（回归，确认单 App 后仍为稿值）\n')
groups21 = {
    'rail 底 / 会话栏 pane': [(20, 60, y, y + 50) for y in (200, 400, 600)],
    '页头底 / 输入 pill': [(600, 900, 40, 60)] * 3,
    '模型键底': [(395, 430, 55, 68)] * 3,
    '引擎栏页头': [(1030, 1250, 120, 140)] * 3,
}
ren21 = Image.open(os.path.join(REND, 'pipoc_tablet_wide_4pane.png')).convert('RGB')
dev21 = load(21, 'light')
print('| 元素 | 稿 | 机 | Δ |')
print('|---|---|---|---|')
for lb, boxes in groups21.items():
    a, b = med(ren21, boxes), med(dev21, boxes, S, OFF)
    print('| %s | %s | %s | %s |' % (lb, pi.hexs(a), pi.hexs(b), pi.dmax(a, b) if a and b else -1))
