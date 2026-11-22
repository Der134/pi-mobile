# -*- coding: utf-8 -*-
"""QB6（终验·两侧同管线）：设备截图（P3）与稿（P3）**都**转 sRGB 后再比 ⇒ 三套遥测条与覆盖率重算。"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\qb6.txt'
THEMES = ['bento', 'neubrutalism', 'skeuomorphic']


def h(c):
    return '#%02X%02X%02X' % c


def d(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def row_sat(im, y, x0, x1, step=6):
    px = [im.getpixel((x, y)) for x in range(x0, x1, step)]
    return sum(max(c) - min(c) for c in px) / len(px)


def find_strip(im, thr=55):
    x0, x1 = int(im.width * 0.08), int(im.width * 0.95)
    run = None
    for y in range(0, int(im.height * 0.40), 2):
        s = row_sat(im, y, x0, x1)
        if s >= thr and run is None:
            run = y
        elif s < thr and run is not None:
            if y - run >= im.height * 0.02:
                return run, y
            run = None
    return (run, int(im.height * 0.40)) if run is not None else (None, None)


def top(im, y0, y1, q=4, n=4):
    cnt = {}
    for y in range(y0, y1, 2):
        for x in range(int(im.width * 0.08), int(im.width * 0.95), 3):
            c = im.getpixel((x, y))
            k = (c[0] // q * q, c[1] // q * q, c[2] // q * q)
            cnt[k] = cnt.get(k, 0) + 1
    tot = sum(cnt.values())
    return [(k, v / tot) for k, v in sorted(cnt.items(), key=lambda kv: -kv[1])[:n]]


L = ['=== QB6 三套终验（**两侧都 P3→sRGB**）===', '']
for tid in THEMES:
    rp = os.path.join(REN, '%s_tablet_wide_engine.png' % tid)
    sp = os.path.join(SHOTS, 'a13h_%s_engine.png' % tid)
    ren = p3_to_srgb(rp).convert('RGB')
    dev = p3_to_srgb(sp).convert('RGB')
    ry0, ry1 = find_strip(ren)
    dy0, dy1 = find_strip(dev)
    L.append('--- %s（稿 %s..%s / 真机 %s..%s）---' % (tid, ry0, ry1, dy0, dy1))
    if ry0 is None or dy0 is None:
        L.append('   条带未检出')
        continue
    rt, dt = top(ren, ry0, ry1), top(dev, dy0, dy1)
    L.append('   稿 top3：%s' % ([(h(c), round(100 * s)) for c, s in rt[:3]],))
    L.append('   真机 top3：%s' % ([(h(c), round(100 * s)) for c, s in dt[:3]],))
    worst = 0
    for c, s in rt:
        if s < 0.05:
            continue
        best = min((d(c, c2), c2) for c2, _ in dt)
        worst = max(worst, best[0])
        L.append('   稿 %s(%.0f%%) → 真机最近 %s  Δ=%.1f %s' % (h(c), s * 100, h(best[1]), best[0],
                                                            '✓' if best[0] <= 10 else ''))
    L.append('   ⇒ 最大 Δ = %.1f  %s' % (worst, 'PASS ✓' if worst <= 10 else 'FAIL'))
    L.append('')
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2200])
