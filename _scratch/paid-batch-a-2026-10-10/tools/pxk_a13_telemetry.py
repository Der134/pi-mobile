# -*- coding: utf-8 -*-
"""PXK：A13 元素级（遥测条首格）：稿与真机都取「图像顶部 25% 内最饱和的主导色」⇒ 结构对齐后比 Δ。"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pxk.txt'
THEMES = ['bento', 'neubrutalism', 'flat', 'memphis', 'dimensional', 'vaporwave', 'skeuomorphic', 'aurora']


def h(c):
    return '#%02X%02X%02X' % c


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def top_strip_color(im):
    """顶部 25% 内：先按（饱和度×出现次数）选出最显著的颜色块，返回其众数色与占比。"""
    w, hh = im.size
    cnt = {}
    tot = 0
    for y in range(0, int(hh * 0.25), 2):
        for x in range(0, w, 4):
            tot += 1
            c = im.getpixel((x, y))
            k = (c[0] // 8 * 8, c[1] // 8 * 8, c[2] // 8 * 8)
            cnt[k] = cnt.get(k, 0) + 1
    if not cnt:
        return None, 0.0
    # 饱和度（max-min）≥40 的才算「色块」，取其中出现最多的
    sat = [(k, v) for k, v in cnt.items() if max(k) - min(k) >= 40]
    if not sat:
        return None, 0.0
    k, v = max(sat, key=lambda kv: kv[1])
    return k, v / tot


L = ['=== PXK A13 元素级复核：遥测条首格（顶部最显著色块）===',
     '%-13s %-9s %-9s %7s  %s' % ('theme', '稿色块', '真机色块', 'Δ', '判定')]
for tid in THEMES:
    rend = os.path.join(REN, '%s_tablet_wide_engine.png' % tid)
    shot = os.path.join(SHOTS, 'a13g_%s_engine.png' % tid)
    if not (os.path.exists(rend) and os.path.exists(shot)):
        L.append('%-13s 缺图' % tid)
        continue
    ren = p3_to_srgb(rend).convert('RGB')
    dev = Image.open(shot).convert('RGB')
    rc, rs = top_strip_color(ren)
    dc, ds = top_strip_color(dev)
    if rc is None or dc is None:
        L.append('%-13s 稿=%s 真机=%s（无色块）' % (tid, rc, dc))
        continue
    d = dist(rc, dc)
    verdict = 'Δ≤10 一致 ✓' if d <= 10 else ('10<Δ≤25 轻微' if d <= 25 else ('25<Δ≤60 可辨' if d <= 60 else 'Δ>60 显著不一致 ✗'))
    L.append('%-13s %-9s %-9s %7.1f  %s（稿占比 %.1f%% / 真机 %.1f%%）' % (
        tid, h(rc), h(dc), d, verdict, rs * 100, ds * 100))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:1800])
