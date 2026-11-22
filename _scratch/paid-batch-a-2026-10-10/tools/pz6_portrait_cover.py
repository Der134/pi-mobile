# -*- coding: utf-8 -*-
"""PZ6：竖屏覆盖率（真机 a13p_*_portrait.png ↔ 稿 <id>_tablet_portrait.png，P3→sRGB 管线）
+ 三布局汇总（4pane / engine / portrait）⇒ 平板可比 66/66 覆盖完成。"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pz6.txt'
THEMES = ['bento', 'swiss', 'glass', 'neubrutalism', 'exaggerated', 'flat', 'dimensional', 'softui',
          'oled', 'hero', 'feature', 'story', 'executive', 'dense', 'organic', 'memphis',
          'vaporwave', 'aurora', 'brutalism', 'skeuomorphic', 'pipoc', 'pipog']
Q = 8


def hist(im, q=Q):
    px = im.resize((min(im.width, 640), min(im.height, 640))).convert('RGB').getdata()
    h = {}
    for r, g, b in px:
        k = (r // q * q, g // q * q, b // q * q)
        h[k] = h.get(k, 0) + 1
    tot = sum(h.values())
    return [(k, v / tot) for k, v in sorted(h.items(), key=lambda x: -x[1])]


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def cover(dev_path, ren_path):
    if not (os.path.exists(dev_path) and os.path.exists(ren_path)):
        return None, []
    ren = p3_to_srgb(ren_path)
    dev = Image.open(dev_path).convert('RGB')
    rh = [(c, s) for c, s in hist(ren) if s >= 0.01][:8]
    dh = hist(dev)
    hit = miss = 0.0
    missing = []
    for c, s in rh:
        if any(dist(c, c2) <= 10 for c2, _ in dh[:60]):
            hit += s
        else:
            miss += s
            missing.append(('#%02X%02X%02X' % c, round(s * 100)))
    return hit / max(1e-9, hit + miss), missing


L = ['=== PZ6 A13 竖屏覆盖率（v1.2.30；P3→sRGB）===',
     '%-13s %-9s %-9s %-9s %s' % ('theme', '4pane', 'engine', 'portrait', '竖屏缺失主色')]
rows = {}
for tid in THEMES:
    p4, m4 = cover(os.path.join(SHOTS, 'a13f_%s_4pane.png' % tid), os.path.join(REN, '%s_tablet_wide_4pane.png' % tid))
    pe, me = cover(os.path.join(SHOTS, 'a13g_%s_engine.png' % tid), os.path.join(REN, '%s_tablet_wide_engine.png' % tid))
    pp, mp = cover(os.path.join(SHOTS, 'a13p_%s_portrait.png' % tid), os.path.join(REN, '%s_tablet_portrait.png' % tid))
    rows[tid] = (p4, pe, pp)
    L.append('%-13s %-9s %-9s %-9s %s' % (
        tid,
        ('%.0f%%' % (p4 * 100)) if p4 is not None else 'n/a',
        ('%.0f%%' % (pe * 100)) if pe is not None else 'n/a',
        ('%.0f%%' % (pp * 100)) if pp is not None else 'n/a',
        ' '.join('%s(%d%%)' % m for m in mp[:3]) if mp else '—'))
all3 = [t for t, v in rows.items() if all(x is not None and x < 0.9 for x in v)]
L.append('')
L.append('**三布局均 <90%% 的稳定候选**：%s' % (all3 or '无'))
L.append('单/双布局 <90%%：%s' % ([t for t, v in rows.items() if any(x is not None and x < 0.9 for x in v)],))
vals = [x for v in rows.values() for x in v if x is not None]
L.append('覆盖率总览：样本 %d 项；中位 %.0f%%；最低 %.0f%%' % (
    len(vals), sorted(vals)[len(vals) // 2] * 100, min(vals) * 100))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2600])
