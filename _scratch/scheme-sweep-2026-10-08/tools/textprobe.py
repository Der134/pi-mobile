# -*- coding: utf-8 -*-
"""量测稿里签名块内的**文字行高**（用于把实现字号校准到稿）。

做法：在指定矩形内找「有墨」的行区间 → 得到每行文字的高度；再按 cap-height≈0.72×fontSize 反推字号。
用法：python textprobe.py <NN> <kind> <x1> <y1> <x2> <y2> [ink_thresh]
"""
import sys

import pi


def ink_rows(img, box, thresh=140):
    px = img.load()
    x1, y1, x2, y2 = box
    rows = []
    for y in range(y1, y2):
        n = 0
        for x in range(x1, x2):
            r, g, b = px[x, y]
            if (r + g + b) / 3 < thresh:
                n += 1
        rows.append((y, n))
    return rows


def segments(rows, min_px=3):
    segs = []
    cur = None
    for y, n in rows:
        if n >= min_px:
            if cur is None:
                cur = [y, y, 0]
            cur[1] = y
            cur[2] = max(cur[2], n)
        else:
            if cur is not None and cur[1] - cur[0] >= 2:
                segs.append(tuple(cur))
            cur = None
    if cur is not None and cur[1] - cur[0] >= 2:
        segs.append(tuple(cur))
    return segs


if __name__ == '__main__':
    a = sys.argv
    n = int(a[1]); kind = a[2]
    box = tuple(int(v) for v in a[3:7])
    th = int(a[7]) if len(a) > 7 else 140
    rid = {'wide_engine': 'tablet_wide_engine', 'wide_4pane': 'tablet_wide_4pane',
           'portrait': 'tablet_portrait'}[kind]
    img = pi.render('%s_%s.png' % (pi.spec(n)['id'], rid))
    segs = segments(ink_rows(img, box, th))
    print('render %s box=%s' % (rid, box))
    for y0, y1, mx in segs:
        h = y1 - y0 + 1
        print('  y %4d..%4d  h=%2d  ink=%3d  → 估计字号 ≈ %.1f' % (y0, y1, h, mx, h / 0.72))
