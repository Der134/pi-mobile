# -*- coding: utf-8 -*-
"""把多套的「签名带」稿/机成对拼成一张长图（每套两行：上稿 下机），便于一次读多套。

用法：python bands.py [pre|post] [from] [to]
"""
import os
import sys

from PIL import Image, ImageDraw

import pi

PHASE = sys.argv[1] if len(sys.argv) > 1 else 'post'
N0 = int(sys.argv[2]) if len(sys.argv) > 2 else 5
N1 = int(sys.argv[3]) if len(sys.argv) > 3 else 22
H = 112


def pair(n):
    s = pi.spec(n)
    r = pi.render('%s_tablet_wide_engine.png' % s['id'])
    sub = 'post' if PHASE == 'post' else ''
    p = os.path.join(pi.outdir(n), sub, 'wide_engine.png')
    if r is None or not os.path.exists(p):
        return None
    d = Image.open(p).convert('RGB')
    r2 = r.crop((0, 0, r.width, 854 - 31))
    d2 = d.crop((251, 78, 3140, d.size[1])).resize(r2.size, Image.LANCZOS)
    return r2.crop((0, 0, r2.width, H)), d2.crop((0, 0, d2.width, H))


rows = []
for n in range(N0, N1 + 1):
    pr = pair(n)
    if pr:
        rows.append((n, pr[0], pr[1]))

W = 1280 + 150
img = Image.new('RGB', (W, len(rows) * (H * 2 + 14) + 12), (238, 238, 238))
dr = ImageDraw.Draw(img)
y = 6
for n, rb, db in rows:
    dr.text((6, y + H // 2), '%02d %s' % (n, pi.spec(n)['id']), fill=(0, 0, 0))
    img.paste(rb, (140, y))
    img.paste(db, (140, y + H + 4))
    dr.line([0, y + H * 2 + 8, W, y + H * 2 + 8], fill=(170, 170, 170))
    y += H * 2 + 14
out = os.path.join(pi.OUT, 'BANDS-%s-%02d-%02d.png' % (PHASE, N0, N1))
img.save(out)
print(out, img.size)
