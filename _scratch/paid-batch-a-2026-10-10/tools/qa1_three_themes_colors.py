# -*- coding: utf-8 -*-
"""QA1（按稿补绘·取证）：三套主题的遥测条 ——
 稿：P3→sRGB（正确管线）与直读两列都打印；
 真机：条带内直方图 top5（确认设备实际渲染值）。"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\qa1.txt'
THEMES = ['bento', 'neubrutalism', 'skeuomorphic']


def h(c):
    return '#%02X%02X%02X' % c


def row_sat(im, y, x0, x1, step=6):
    px = [im.getpixel((x, y)) for x in range(x0, x1, step)]
    return sum(max(c) - min(c) for c in px) / len(px)


def find_strip(im, thr=55, hfrac=0.40, minh=0.02):
    x0, x1 = int(im.width * 0.08), int(im.width * 0.95)
    run = None
    for y in range(0, int(im.height * hfrac), 2):
        s = row_sat(im, y, x0, x1)
        if s >= thr and run is None:
            run = y
        elif s < thr and run is not None:
            if y - run >= im.height * minh:
                return run, y
            run = None
    return (run, int(im.height * hfrac)) if run is not None else (None, None)


def top5(im, y0, y1, x0f=0.08, x1f=0.95, q=4):
    cnt = {}
    for y in range(y0, y1, 2):
        for x in range(int(im.width * x0f), int(im.width * x1f), 3):
            c = im.getpixel((x, y))
            k = (c[0] // q * q, c[1] // q * q, c[2] // q * q)
            cnt[k] = cnt.get(k, 0) + 1
    tot = sum(cnt.values())
    return [(h(k), round(100 * v / tot, 1)) for k, v in sorted(cnt.items(), key=lambda kv: -kv[1])[:5]]


L = ['=== QA1 三套遥测条取色（稿：P3→sRGB 与直读；真机：条带 top5）===', '']
for tid in THEMES:
    rp = os.path.join(REN, '%s_tablet_wide_engine.png' % tid)
    sp = os.path.join(SHOTS, 'a13g_%s_engine.png' % tid)
    print('---', tid)
    if not (os.path.exists(rp) and os.path.exists(sp)):
        L.append('%-13s 缺图' % tid)
        continue
    A = p3_to_srgb(rp).convert('RGB')
    B = Image.open(rp).convert('RGB')
    dev = Image.open(sp).convert('RGB')
    ay0, ay1 = find_strip(A)
    by0, by1 = find_strip(B)
    dy0, dy1 = find_strip(dev)
    L.append('--- %s（稿条带 P3→sRGB y=%s..%s；直读 y=%s..%s；真机 y=%s..%s）---' % (tid, ay0, ay1, by0, by1, dy0, dy1))
    if ay0 is not None:
        L.append('   稿(P3→sRGB) top5：%s' % (top5(A, ay0, ay1),))
    if by0 is not None:
        L.append('   稿(直读)      top5：%s' % (top5(B, by0, by1),))
    if dy0 is not None:
        L.append('   真机          top5：%s' % (top5(dev, dy0, dy1),))
    L.append('')
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2200])
