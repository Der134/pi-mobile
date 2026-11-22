# -*- coding: utf-8 -*-
"""bento engine 缺蓝定位：在稿与真机（各转 P3->sRGB）中找 #0050D8 模糊簇，输出 bbox/占比。"""
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from p3cmp import p3_to_srgb  # noqa

REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders\bento_tablet_wide_engine.png'
DEV = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots\a13g_bento_engine.png'
TARGET = np.array([0x00, 0x50, 0xD8], dtype=float)


def clusters(path, tag, tol=14, scale=8):
    im = p3_to_srgb(path)
    arr = np.asarray(im).astype(float)
    h, w, _ = arr.shape
    small = arr[::scale, ::scale]
    dist = np.sqrt(((small - TARGET) ** 2).sum(axis=2))
    mask = dist <= tol
    # 连通域（4 邻接，用简单 BFS）
    from collections import deque
    seen = np.zeros(mask.shape, dtype=bool)
    comps = []
    ys, xs = np.where(mask)
    for y0, x0 in zip(ys, xs):
        if seen[y0, x0]:
            continue
        q = deque([(y0, x0)])
        seen[y0, x0] = True
        minx = maxx = x0
        miny = maxy = y0
        n = 0
        while q:
            y, x = q.popleft()
            n += 1
            minx = min(minx, x); maxx = max(maxx, x)
            miny = min(miny, y); maxy = max(maxy, y)
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < mask.shape[0] and 0 <= nx < mask.shape[1] and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    q.append((ny, nx))
        comps.append((n * scale * scale, (minx * scale, miny * scale, maxx * scale, maxy * scale)))
    comps.sort(key=lambda t: -t[0])
    total = h * w
    print('== %s  %dx%d ==' % (tag, w, h))
    for n, (x1, y1, x2, y2) in comps[:12]:
        print('  area=%7d (%.2f%%)  bbox=(%d,%d)-(%d,%d)  rel: x %.1f%%-%.1f%% y %.1f%%-%.1f%%' % (
            n, 100.0 * n / total, x1, y1, x2, y2,
            100.0 * x1 / w, 100.0 * x2 / w, 100.0 * y1 / h, 100.0 * y2 / h))
    return im


clusters(REN, '稿 bento engine')
clusters(DEV, '真机 bento engine')

# 直接采样稿的日志块区域（稿 1280x854 显示，原图尺寸以上面输出为准）
im_r = p3_to_srgb(REN)
w, h = im_r.size
print('render size', w, h)
# 日志块大约在显示 y=618/854 => 0.72
for fy in (0.70, 0.72, 0.74):
    px = im_r.load()
    print('  render y=%.2f med=%s' % (fy, px[int(w * 0.5), int(h * fy)]))
im_d = p3_to_srgb(DEV)
wd, hd = im_d.size
for fy in (0.88, 0.90, 0.92):
    px = im_d.load()
    print('  dev y=%.2f med=%s' % (fy, px[int(wd * 0.5), int(hd * fy)]))
