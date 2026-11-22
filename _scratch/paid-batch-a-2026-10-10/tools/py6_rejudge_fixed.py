# -*- coding: utf-8 -*-
"""PY6（修正 py5 的逻辑错误）：目标色 = 稿在 **sRGB 直读**下该主题的显著块色；再到**真机**里搜同族（Δ≤40）。
输出：目标色（稿）/ 稿占比 / 真机同族占比 / 真机众数色 / Δ ⇒ 判「存在 or 缺失」。"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image  # noqa

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\py6.txt'

# (主题, 旧口径缺失色) —— 用 sRGB 直读重新取色后再在真机里搜
CASES = [('skeuomorphic', '482810'), ('bento', '0050D8'), ('neubrutalism', 'F8D830'),
         ('flat', '0088E8'), ('dimensional', '0060F0'), ('memphis', 'F8C848'),
         ('vaporwave', '000080'), ('aurora', '004040')]


def h(c):
    return '#%02X%02X%02X' % c


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def top_block(im, x0f=0.02, x1f=0.98, y0f=0.02, y1f=0.25):
    """取该区域里「最显著的饱和色块」作为目标色（sRGB 直读下的稿色）。"""
    w, hh = im.size
    cnt = {}
    tot = 0
    for y in range(int(hh * y0f), int(hh * y1f), 2):
        for x in range(int(w * x0f), int(w * x1f), 3):
            tot += 1
            c = im.getpixel((x, y))
            k = (c[0] // 8 * 8, c[1] // 8 * 8, c[2] // 8 * 8)
            cnt[k] = cnt.get(k, 0) + 1
    sat = [(k, v) for k, v in cnt.items() if max(k) - min(k) >= 60]
    if not sat:
        return None, 0.0
    k, v = max(sat, key=lambda kv: kv[1])
    return k, v / tot


def probe(im, target, tol=12, search=40):
    w, hh = im.size
    tot = same = near = 0
    cnt = {}
    for y in range(0, hh, 3):
        for x in range(0, w, 3):
            tot += 1
            c = im.getpixel((x, y))
            d = dist(c, target)
            if d <= tol:
                same += 1
            if d <= search:
                near += 1
                k = (c[0] // 8 * 8, c[1] // 8 * 8, c[2] // 8 * 8)
                cnt[k] = cnt.get(k, 0) + 1
    best = max(cnt.items(), key=lambda kv: kv[1])[0] if cnt else None
    return same / tot, near / tot, best, (dist(best, target) if best else None)


L = ['=== PY6 修正口径重判（目标=稿 sRGB 直读的显著块色；在**真机**里搜同族）===',
     '%-13s %-9s %-9s %-11s %-11s %6s  %s' % ('theme', '稿目标色', '稿占比', '真机同族占比', '真机众数色', 'Δ', '判定')]
for tid, hexs_old in CASES:
    rp = os.path.join(REN, '%s_tablet_wide_engine.png' % tid)
    sp = os.path.join(SHOTS, 'a13g_%s_engine.png' % tid)
    if not (os.path.exists(rp) and os.path.exists(sp)):
        L.append('%-13s 缺图' % tid)
        continue
    ren_s = Image.open(rp).convert('RGB')          # 修正口径：稿按 sRGB 直读
    dev = Image.open(sp).convert('RGB')
    tgt, rshare = top_block(ren_s)
    if tgt is None:
        # 回退：用旧口径缺失色
        tgt = tuple(int(hexs_old[i:i + 2], 16) for i in (0, 2, 4))
        rshare = 0.0
    dshare, near, best, dd = probe(dev, tgt)
    verdict = ('存在（Δ≤40 且占比同量级）' if (best and dd is not None and dd <= 40 and near > 0.02)
               else ('**真机无同族块**' if not best else '**占比极低/Δ偏大**'))
    L.append('%-13s %-9s %7.1f%%  %8.1f%%   %-11s %6s  %s' % (
        tid, h(tgt), rshare * 100, near * 100, h(best) if best else '—',
        ('%.0f' % dd) if dd is not None else '—', verdict))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2000])
