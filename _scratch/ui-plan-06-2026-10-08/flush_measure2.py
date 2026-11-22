# -*- coding: utf-8 -*-
"""精确量「指标胶囊组右缘 ↔ 聊天栏右框」：先定聊天栏右分隔线，再在聊天栏内找最后一颗胶囊。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image      # noqa: E402
import pi                  # noqa: E402

DEV = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\06-flat\r2fix2\wide_4pane.png'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders\flat_tablet_wide_4pane.png'
S, OFF = 2.5, 31


def divider_x(img, y_px, x0, x1):
    """找竖直分隔线：该列在给定 y 附近连续多行都是“浅灰线”。"""
    px = img.load()
    cands = []
    for x in range(x0, x1):
        cnt = 0
        for y in range(y_px - 120, y_px + 120, 4):
            r, g, b = px[x, y][:3]
            if 200 < r < 250 and 200 < g < 250 and 200 < b < 250:
                cnt += 1
        cands.append((cnt, x))
    cands.sort(reverse=True)
    return cands[0][1] if cands and cands[0][0] > 20 else None


def last_soft_x(img, y0, y1, x0, x1, soft, tol=14):
    px = img.load()
    for x in range(x1, x0, -1):
        for y in range(y0, y1):
            c = px[x, y][:3]
            if max(abs(c[i] - soft[i]) for i in range(3)) <= tol:
                return x
    return None


for tag, path, scale, off, soft, ypanel in [
        ('稿 06', REN, 1.0, 0, pi.spec(6)['accentSoft'], 300),
        ('机 06', DEV, S, OFF, pi.spec(6)['accentSoft'], 300)]:
    im = Image.open(path).convert('RGB')
    dx = divider_x(im, int((ypanel + off) * scale), int(900 * scale), int(1150 * scale))
    if dx is None:
        print(tag, '未找到分隔线')
        continue
    soft_x = last_soft_x(im, int((48 + off) * scale), int((76 + off) * scale),
                         int(360 * scale), dx - 2, soft)
    print('%s：聊天栏右框 x=%d（%.1fdp）  胶囊组右缘 x=%s（%.1fdp）  间距=%.1fdp'
          % (tag, dx, dx / scale, soft_x, (soft_x or 0) / scale, (dx - (soft_x or 0)) / scale))
