# -*- coding: utf-8 -*-
"""v1.1.74 复验：15 工作区框 = 稿 #D8E0D0；05 / 17 输入 pill = 稿值。"""
import os
import sys
from collections import Counter

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi
import pick
from p3cmp import p3_to_srgb

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-22-2026-10-09'
S, OFF = 2.5, 31


def rail(label, wait=2.0):
    xml = pi.dump('r')
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').strip()
        w, h = nd['box'][2] - nd['box'][0], nd['box'][3] - nd['box'][1]
        if w < 300 and h < 300 and d.startswith(label):
            pi.tap(nd['cx'], nd['cy'], wait)
            return True
    return False


def band(img, target, tol=4, x0=1000, x1=1270, mf=0.4):
    """在 4pane 引擎栏 (dp) 找目标色横带。"""
    px = img.load()
    W, H = img.size
    rng = list(range(int(x0 * S), min(int(x1 * S), W), 6))
    hits = []
    for y in range(0, H):
        n = sum(1 for x in rng if pi.dmax(px[x, y][:3], target) <= tol)
        if n > len(rng) * mf:
            hits.append(y / S - OFF)
    return (round(hits[0], 1), round(hits[-1], 1), len(hits)) if hits else None


def pill(img):
    px = img.load()
    c = Counter(px[x, int((765 + OFF) * S)][:3] for x in range(int(500 * S), int(880 * S), 4))
    return c.most_common(1)[0][0]


pi.rotate('landscape')
for n, kind in ((15, 'workdir'), (5, 'pill'), (17, 'pill')):
    print('select %02d -> %s' % (n, pick.select(n)))
    rail('聊天')
    img = p3_to_srgb(os.path.join(OUT, 'v74_%02d.png' % n)) if False else None
    shot = pi.shot('v74_%02d.png' % n, tag='ui-plan-22-2026-10-09')
    img = p3_to_srgb(os.path.join(r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08',
                                  'ui-plan-22-2026-10-09', 'v74_%02d.png' % n))
    if kind == 'workdir':
        print('   15 工作区框带 #D8E0D0:', band(img, (0xD8, 0xE0, 0xD0)))
    else:
        print('   %02d 输入 pill 主色: %s' % (n, pi.hexs(pill(img))))
