# -*- coding: utf-8 -*-
"""R1 结构/导航：量测栏位边界（rail 宽度、各 pane 起止 x、页头 y）并对比稿↔真机。

用法：python layout.py <NN> [kind]
"""
import io
import os
import sys

from PIL import Image

import cmp as C
import pi

# 4pane 里用「背景色变化」找栏边界：取多条扫描线，统计出现次数多的边界 x
SCAN_Y = (300, 700, 1100, 1500, 1900)


def edges_x(img, y, thresh=8, xmax=None):
    px = img.load()
    xmax = xmax or img.width
    out = []
    prev = None
    for x in range(0, xmax):
        c = px[x, y]
        if prev is not None and max(abs(c[i] - prev[i]) for i in range(3)) > thresh:
            out.append(x)
        prev = c
    return out


def strong_edges(img, xmax=None):
    from collections import Counter
    cnt = Counter()
    for y in SCAN_Y:
        if y >= img.height:
            continue
        for x in edges_x(img, y, xmax=xmax):
            cnt[x] += 1
    return sorted([(x, c) for x, c in cnt.items() if c >= 3])


def edges_y(img, x, thresh=8, ymax=None):
    px = img.load()
    ymax = ymax or img.height
    out = []
    prev = None
    for y in range(0, ymax):
        c = px[x, y]
        if prev is not None and max(abs(c[i] - prev[i]) for i in range(3)) > thresh:
            out.append(y)
        prev = c
    return out


def report(n, kind='wide_4pane'):
    r, d, off = C.load_pair(n, kind)
    if r is None:
        print('MISSING')
        return
    lines = ['# %02d %s %s  对齐偏移=%s  尺寸=%s' % (n, pi.spec(n)['id'], kind, off, r.size)]
    if kind == 'wide_4pane':
        re_ = strong_edges(r)
        de = strong_edges(d)
        lines.append('稿 竖向边界(出现≥3次): %s' % re_[:24])
        lines.append('真机 竖向边界(出现≥3次): %s' % de[:24])
        lines.append('稿 栏宽: %s' % [re_[i + 1][0] - re_[i][0] for i in range(min(len(re_) - 1, 6))])
        lines.append('真机 栏宽: %s' % [de[i + 1][0] - de[i][0] for i in range(min(len(de) - 1, 6))])
        # 页头 y：在 chat pane 中列取竖向边界
        for tag, im in (('稿', r), ('真机', d)):
            ys = edges_y(im, 700)
            lines.append('%s x=700 横向边界前 20: %s' % (tag, ys[:20]))
    txt = '\n'.join(lines)
    io.open(os.path.join(pi.outdir(n), 'layout_%s.txt' % kind), 'w', encoding='utf-8').write(txt)
    print(txt)


if __name__ == '__main__':
    n = int(sys.argv[1])
    k = sys.argv[2] if len(sys.argv) > 2 else 'wide_4pane'
    report(n, k)
