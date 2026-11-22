# -*- coding: utf-8 -*-
"""局部放大比对：稿（上）↔ 真机（下），2× 或 3×，用于逐元素核对。

用法：python zoom.py <NN> <kind> <x1> <y1> <x2> <y2> [zoom] [label]
  kind ∈ wide_4pane | wide_engine | portrait
坐标是**渲染图坐标系**（1280×854 或 854×1280）。
"""
import os
import sys

from PIL import Image, ImageDraw

import cmp as C
import pi


def zoom(n, kind, box, z=2.0, label=''):
    r, d, _ = C.load_pair(n, kind)
    if r is None:
        print('MISSING', n, kind)
        return None
    rc = r.crop(box)
    dc = d.crop(box)
    w, h = int(rc.width * z), int(rc.height * z)
    rc = rc.resize((w, h), Image.LANCZOS)
    dc = dc.resize((w, h), Image.LANCZOS)
    c = Image.new('RGB', (w + 16, h * 2 + 60), (240, 240, 240))
    dr = ImageDraw.Draw(c)
    dr.text((8, 6), '%02d %s %s box=%s zoom=%.1f %s' % (n, pi.spec(n)['id'], kind, box, z, label),
            fill=(0, 0, 0))
    dr.text((8, h + 30), 'DEVICE', fill=(0, 0, 200))
    dr.text((8, 20), 'RENDER', fill=(190, 0, 0))
    c.paste(rc, (8, 36))
    c.paste(dc, (8, h + 52))
    p = os.path.join(pi.outdir(n), 'zoom_%s_%d_%d.png' % (kind, box[0], box[1]))
    c.save(p)
    print(p, c.size)
    return p


if __name__ == '__main__':
    a = sys.argv
    n = int(a[1]); kind = a[2]
    box = tuple(int(v) for v in a[3:7])
    z = float(a[7]) if len(a) > 7 else 2.0
    lab = a[8] if len(a) > 8 else ''
    zoom(n, kind, box, z, lab)
