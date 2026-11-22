# -*- coding: utf-8 -*-
"""PXH：A13 复核（v1.2.30 新图）—— 两布局主色覆盖率 + 跨布局稳定候选。"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pxh.txt'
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


def cover(dev_path, ren_path, topn=8, min_share=0.01):
    if not (os.path.exists(dev_path) and os.path.exists(ren_path)):
        return None, []
    ren = p3_to_srgb(ren_path)
    dev = Image.open(dev_path).convert('RGB')
    rh = [(c, s) for c, s in hist(ren) if s >= min_share][:topn]
    dh = hist(dev)
    hit = miss = 0.0
    missing = []
    for c, s in rh:
        if any(dist(c, c2) <= 10 for c2, _ in dh[:60]):
            hit += s
        else:
            miss += s
            missing.append(('#%02X%02X%02X' % c, round(s * 100)))
    return (hit / max(1e-9, hit + miss), missing), len(rh)


THEMES = ['bento', 'flat', 'dimensional', 'neubrutalism', 'organic', 'memphis', 'vaporwave',
          'aurora', 'dense', 'skeuomorphic']
L = ['=== PXH A13 复核（v1.2.30 新图）===',
     '%-13s %-16s %-16s' % ('theme', '4pane 覆盖/缺失', 'engine 覆盖/缺失')]
rows = {}
for tid in THEMES:
    a, _ = cover(os.path.join(SHOTS, 'a13f_%s_4pane.png' % tid), os.path.join(REN, '%s_tablet_wide_4pane.png' % tid))
    b, _ = cover(os.path.join(SHOTS, 'a13g_%s_engine.png' % tid), os.path.join(REN, '%s_tablet_wide_engine.png' % tid))
    rows[tid] = (a, b)
    L.append('%-13s %-16s %-16s' % (tid,
                                    '%.0f%% %s' % (a[0] * 100, a[1][:2]) if a else '缺图',
                                    '%.0f%% %s' % (b[0] * 100, b[1][:2]) if b else '缺图'))
both = [t for t, (a, b) in rows.items() if a and b and a[0] < 0.9 and b[0] < 0.9]
L.append('')
L.append('两布局均 <90%% 的稳定候选：%s' % (both or '无'))
L.append('单布局 <90%%：%s' % ([t for t, (a, b) in rows.items() if (a and a[0] < 0.9) or (b and b[0] < 0.9)],))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2200])
