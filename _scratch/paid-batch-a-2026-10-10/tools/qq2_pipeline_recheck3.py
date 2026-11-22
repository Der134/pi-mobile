# -*- coding: utf-8 -*-
"""QQ2 正确管线复核：device(P3->sRGB) vs render(raw)，三套 v1.2.30 截图（改动前）。"""
import sys
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'


def h(c):
    return '#%02X%02X%02X' % c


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


def top(im, y0, y1, q=4, n=6):
    cnt = {}
    for y in range(y0, y1, 2):
        for x in range(int(im.width * 0.08), int(im.width * 0.95), 3):
            c = im.getpixel((x, y))
            k = (c[0] // q * q, c[1] // q * q, c[2] // q * q)
            cnt[k] = cnt.get(k, 0) + 1
    tot = sum(cnt.values())
    return [(k, v / tot) for k, v in sorted(cnt.items(), key=lambda kv: -kv[1])[:n]]


for tid in ('bento', 'neubrutalism', 'skeuomorphic'):
    ren = Image.open('%s\\%s_tablet_wide_engine.png' % (REN, tid)).convert('RGB')
    dev = p3_to_srgb('%s\\a13g_%s_engine.png' % (SHOTS, tid)).convert('RGB')
    ry0, ry1 = find_strip(ren)
    dy0, dy1 = find_strip(dev)
    print('=== %s  render strip %s..%s  device strip %s..%s ===' % (tid, ry0, ry1, dy0, dy1))
    rt = top(ren, ry0, ry1)
    dt = top(dev, dy0, dy1)
    print('  render top: %s' % [(h(c), round(100 * s)) for c, s in rt])
    print('  device top: %s' % [(h(c), round(100 * s)) for c, s in dt])
    worst = 0.0
    for c, s in rt:
        if s < 0.05:
            continue
        best = min((sum((a - b) ** 2 for a, b in zip(c, c2)) ** 0.5, c2, s2) for c2, s2 in dt)
        worst = max(worst, best[0])
        print('    render %s(%.0f%%) -> device nearest %s(%.0f%%) Δ=%.1f' % (
            h(c), 100 * s, h(best[1]), 100 * best[2], best[0]))
    print('  => worst Δ = %.1f' % worst)
