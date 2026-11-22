# -*- coding: utf-8 -*-
"""v1.1.62 复验：页头三项指标是否**贴紧聊天框右框**。

方法：① 找聊天栏/引擎栏之间的竖直分隔线（列方向长 run 的近 border 色）；
      ② 在第 2 行找 accentSoft 胶囊 run，取最右者右缘；
      ③ 两者之差 = 间距（dp）。稿与真机用同一方法。
"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image      # noqa: E402
import pi                  # noqa: E402

REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
S, OFF = 2.5, 31


def divider(img, x0, x1, y0, y1, border):
    px = img.load()
    best = (0, None)
    for x in range(x0, x1):
        n = sum(1 for y in range(y0, y1, 3)
                if max(abs(px[x, y][i] - border[i]) for i in range(3)) <= 10)
        if n > best[0]:
            best = (n, x)
    return best


def last_soft(img, y0, y1, x0, x1, soft, tol, minrun):
    px = img.load()
    cols = []
    for x in range(x0, x1):
        cols.append(any(max(abs(px[x, y][i] - soft[i]) for i in range(3)) <= tol
                        for y in range(y0, y1)))
    runs, s = [], None
    for i, h in enumerate(cols):
        if h and s is None:
            s = i
        elif not h and s is not None:
            if i - s > minrun:
                runs.append((x0 + s, x0 + i - 1))
            s = None
    if s is not None:
        runs.append((x0 + s, x1 - 1))
    return runs


def report(tag, img, scale, off, soft, border, dx0, dx1):
    im = img.convert('RGB')
    W, H = im.size
    ya = min(int((160 + off) * scale), H - 2)
    yb = min(int((1100 + off) * scale), H - 1)
    n, x_div = divider(im, int(dx0 * scale), min(int(dx1 * scale), W - 1), ya, yb, border)
    runs = last_soft(im, int((46 + off) * scale), int((80 + off) * scale),
                     int((350 + off * 0) * scale), x_div or int(dx1 * scale), soft,
                     12, int(8 * scale))
    if not runs:
        print('%s: 未找到胶囊 run' % tag)
        return
    a, b = runs[-1]
    print('%s: 分隔线 x=%.1fdp（命中 %d 行）  胶囊 run=%s  最右胶囊右缘=%.1fdp  间距=%.1fdp'
          % (tag, x_div / scale, n,
             [(round(u / scale, 1), round(v / scale, 1)) for u, v in runs],
             b / scale, x_div / scale - b / scale))


spec = pi.spec(6)
print('=== 稿（06 flat 4pane）===')
report('稿', Image.open(os.path.join(REND, 'flat_tablet_wide_4pane.png')), 1.0, 0,
       spec['accentSoft'], spec['border'], 900, 1100)
print('\n=== 真机 v1.1.62（06 flat 4pane）===')
p = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\06-flat\r4\wide_4pane.png'
if os.path.exists(p):
    report('机', Image.open(p), S, OFF, spec['accentSoft'], spec['border'], 900, 1100)
else:
    print('缺 %s' % p)
