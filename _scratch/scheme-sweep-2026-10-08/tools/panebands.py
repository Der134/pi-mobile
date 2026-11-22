# -*- coding: utf-8 -*-
"""4pane 引擎栏（窄槽）签名区成对拼图：左=稿、右=真机（post）。

用法：python panebands.py [from] [to]
真机裁剪：x 2400..3200（=960..1280dp，含 rail 补偿）、y 从 31dp 偏移后的 700px 起。
"""
import os
import sys

from PIL import Image, ImageDraw

import pi

N0 = int(sys.argv[1]) if len(sys.argv) > 1 else 5
N1 = int(sys.argv[2]) if len(sys.argv) > 2 else 22
H = 240
W = 320


def pair(n):
    s = pi.spec(n)
    r = pi.render('%s_tablet_wide_4pane.png' % s['id'])
    p = os.path.join(pi.outdir(n), 'post', 'wide_4pane.png')
    if r is None or not os.path.exists(p):
        return None
    d = Image.open(p).convert('RGB')
    rb = r.crop((960, 380, 1280, 380 + H))
    db = d.crop((2400, 78 + 380 * 5 // 2, 3200, 78 + (380 + H) * 5 // 2)).resize((W, H), Image.LANCZOS)
    return rb, db


rows = [n for n in range(N0, N1 + 1) if pair(n)]
if not rows:
    raise SystemExit('no data')
img = Image.new('RGB', (150 + W * 2 + 10, len(rows) * (H + 10) + 10), (238, 238, 238))
dr = ImageDraw.Draw(img)
y = 5
for n in rows:
    rb, db = pair(n)
    dr.text((4, y + H // 2), '%02d %s' % (n, pi.spec(n)['id']), fill=(0, 0, 0))
    img.paste(rb, (146, y))
    img.paste(db, (146 + W + 6, y))
    dr.line([0, y + H + 4, img.width, y + H + 4], fill=(170, 170, 170))
    y += H + 10
out = os.path.join(pi.OUT, 'PANEBANDS-%02d-%02d.png' % (N0, N1))
img.save(out)
print(out, img.size)
