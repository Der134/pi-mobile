# -*- coding: utf-8 -*-
"""精确量：页头下边线（= 聊天栏宽度）右端 ↔ 第 2 行指标胶囊组右缘；稿 vs 真机，并跨套。

判据：首页头「下边线」是该 Container 的 bottom border，横向铺满聊天栏 ⇒ 用它取聊天栏右端，
比猜分隔线可靠。
"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image      # noqa: E402
import pi                  # noqa: E402

REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
DEV = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\06-flat\r2fix2\wide_4pane.png'
S, OFF = 2.5, 31


def band_right(img, y0, y1, x0, x1, target, tol):
    px = img.load()
    best = None
    for x in range(x1, x0, -1):
        for y in range(y0, y1):
            c = px[x, y][:3]
            if max(abs(c[i] - target[i]) for i in range(3)) <= tol:
                best = x
                break
        if best:
            return best
    return None


def find_header_border(img, y0, y1, x0, x1, tag):
    """找页头下边线：某一行在 [x0,x1] 内长 run 的浅灰线；返回 (y, x_start, x_end)。"""
    px = img.load()
    best = (0, None, None, None)
    for y in range(y0, y1):
        run = 0
        xs = None
        xe = None
        for x in range(x0, x1):
            r, g, b = px[x, y][:3]
            if 190 < r < 250 and 190 < g < 250 and 190 < b < 250:
                if xs is None:
                    xs = x
                xe = x
                run += 1
        if xs is not None and (xe - xs) > best[0]:
            best = (xe - xs, y, xs, xe)
    print('  %s 页头下边线: y=%s x=%s..%s 长=%s' % (tag, best[1], best[2], best[3], best[0]))
    return best


print('=== 06 flat ===')
ren = Image.open(os.path.join(REND, 'flat_tablet_wide_4pane.png')).convert('RGB')
find_header_border(ren, 90, 120, 340, 1000, '稿')
cr = band_right(ren, 46, 80, 400, 1000, pi.spec(6)['accentSoft'], 12)
print('  稿 胶囊组右缘 x=%s' % cr)
dev = Image.open(DEV).convert('RGB')
find_header_border(dev, int((90 + OFF) * S), int((120 + OFF) * S), int(340 * S), int(1050 * S), '机')
crd = band_right(dev, int((46 + OFF) * S), int((80 + OFF) * S), int(400 * S), int(1050 * S),
                 pi.spec(6)['accentSoft'], 16)
print('  机 胶囊组右缘 x=%s（%.1fdp）' % (crd, crd / S if crd else -1))

print('\n=== 跨套（稿）：页头下边线右端 - 胶囊组右缘 ===')
print('| 套 | 页头右端(dp) | 胶囊组右缘(dp) | 间距(dp) |')
print('|---|---|---|---|')
for n in (1, 2, 4, 5, 6, 7, 8, 12, 16, 17, 21):
    sid = pi.spec(n)['id']
    p = os.path.join(REND, '%s_tablet_wide_4pane.png' % sid)
    if not os.path.exists(p):
        continue
    im = Image.open(p).convert('RGB')
    _, _, _, xe = find_header_border(im, 90, 125, 340, 1010, sid)
    c = band_right(im, 44, 82, 400, xe or 1000, pi.spec(n)['accentSoft'], 12)
    print('| %02d %s | %s | %s | %s |' % (n, sid, xe, c, '—' if (c is None or xe is None) else xe - c))
