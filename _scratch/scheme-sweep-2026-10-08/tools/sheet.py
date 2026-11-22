# -*- coding: utf-8 -*-
"""每套一张「复核单」：4pane 并排 + 引擎页（内容列归一化）并排 + 签名区 1:1 放大。

用法：python sheet.py <NN> [--all]
产出：<outdir>/SHEET.png
"""
import io
import os
import sys

from PIL import Image, ImageChops, ImageDraw

import cmp as C
import pi

# 真机内容列（设备 px）：rail 0..190；内容左右各留 60px 边距
CONTENT_X = {'wide_engine': (251, 3140), 'portrait': (251, 2075)}


def content_pair(n, kind, off=None):
    rid = C.KINDS[kind][0]
    r = pi.render('%s_%s.png' % (pi.spec(n)['id'], rid))
    p = os.path.join(pi.outdir(n), kind + '.png')
    if r is None or not os.path.exists(p):
        return None, None, None
    d = Image.open(p).convert('RGB')
    W, H = r.size
    if off is None:
        off = C.align_off(r, d)
        if not (20 <= off <= 70):
            off = 31
    x1, x2 = CONTENT_X[kind]
    off_dev = int(round(off * pi.SCALE))
    dc = d.crop((x1, off_dev, x2, d.size[1]))
    r2 = r.crop((0, 0, W, H - off))
    d2 = dc.resize(r2.size, Image.LANCZOS)
    return r2, d2, off


def band(img, y1, y2):
    return img.crop((0, max(0, y1), img.width, min(img.height, y2)))


def sheet(n, force=False):
    d = pi.outdir(n)
    out = os.path.join(d, 'SHEET.png')
    if os.path.exists(out) and not force:
        return out
    r4, d4, off4 = C.load_pair(n, 'wide_4pane')
    re_, de, offe = content_pair(n, 'wide_engine')
    if r4 is None or re_ is None:
        return None
    SC = 0.5
    def half(im):
        return im.resize((int(im.width * SC), int(im.height * SC)), Image.LANCZOS)
    r4h, d4h, reh, deh = half(r4), half(d4), half(re_), half(de)
    W = r4h.width + d4h.width + 30
    H = 26 + r4h.height + 24 + reh.height + 24 + 100 + 16
    c = Image.new('RGB', (W, H), (238, 238, 238))
    dr = ImageDraw.Draw(c)
    y = 6
    dr.text((6, y), '%02d %s — 4pane（左稿/右真机，对齐偏移 %s）' % (n, pi.spec(n)['id'], off4), fill=(0, 0, 0))
    y += 20
    c.paste(r4h, (10, y)); c.paste(d4h, (10 + r4h.width + 10, y))
    y += r4h.height + 22
    dr.text((6, y), 'engine 页（内容列归一化，左稿/右真机，偏移 %s）' % offe, fill=(0, 0, 0))
    y += 20
    c.paste(reh, (10, y)); c.paste(deh, (10 + reh.width + 10, y))
    y += reh.height + 22
    dr.text((6, y), '签名区 1:1（上稿 / 下真机）', fill=(0, 0, 0))
    y += 20
    bandh = 96
    rb = re_.crop((0, 0, re_.width, bandh))
    db = de.crop((0, 0, de.width, bandh))
    c.paste(rb, (10, y)); c.paste(db, (10, y + bandh + 4))
    c.save(out)
    return out


if __name__ == '__main__':
    if '--all' in sys.argv:
        for n in pi.SWEEP:
            p = sheet(n)
            print(n, p)
    else:
        print(sheet(int(sys.argv[1]), force=True))
