# -*- coding: utf-8 -*-
"""手机侧 5 视图：稿 vs 机 的行特征带（同法），输出可比对的带表。"""
import os

from PIL import Image

D = r'F:\workspace\pi-mobile\_scratch\ui-plan-phone-2026-10-09'
R = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
PAIRS = [
    ('chat', 'p21_chat.png', 'pipoc_phone_portrait_chat.png'),
    ('engine', 'p21_engine.png', 'pipoc_phone_portrait_engine.png'),
    ('settings', 'p21_settings.png', 'pipoc_phone_portrait_settings.png'),
    ('mcp', 'p21_mcp.png', 'pipoc_phone_portrait_mcp_hub.png'),
    ('landscape', 'p21_landscape.png', 'pipoc_phone_landscape.png'),
]


def bands(img, scale, hdp):
    """返回 [(y0,y1,主色,平均墨像素数)]；按 dp 输出。"""
    px = img.load()
    W, H = img.size
    x0, x1 = int(0.06 * W), int(0.94 * W)
    step = max(2, int(2 * scale))
    out = []
    cur = None
    for ydp in range(0, int(hdp)):
        y = int(ydp * scale)
        cols = [px[x, y] for x in range(x0, x1, step * 2)]
        col = max(set(cols), key=cols.count)
        ink = sum(1 for c in cols if sum(c) < 430)
        diff = sum(1 for c in cols if max(abs(c[i] - col[i]) for i in range(3)) > 8)
        key = ('%02X%02X%02X' % col, ink > len(cols) * 0.03, diff > len(cols) * 0.15)
        if cur is None or key != cur[0]:
            if cur and ydp - cur[1] >= 8:
                out.append((cur[1], ydp - 1) + cur[0])
            cur = (key, ydp)
    if cur:
        out.append((cur[1], int(hdp) - 1) + cur[0])
    return out


for name, devf, renf in PAIRS:
    dp = Image.open(os.path.join(D, devf)).convert('RGB')
    rp = Image.open(os.path.join(R, renf)).convert('RGB')
    dw, dh = dp.size
    land = dw > dh
    scale = 4.0
    hdp = dh / scale
    print('=== %s ===  机%dx%d（%.0f dp 高）｜稿%dx%d' % (name, dw, dh, hdp, rp.size[0], rp.size[1]))
    for tag, img, sc, hh in (('稿', rp, 1.0, rp.size[1]), ('机', dp, scale, hdp)):
        bs = bands(img, sc, hh)
        txt = ' '.join('%s%d..%d%s' % (c, a, b, '*' if ink else '') for a, b, c, ink, _ in bs[:9])
        print('  %s: %s' % (tag, txt))
