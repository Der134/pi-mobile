# -*- coding: utf-8 -*-
"""页头第 2 行「指标胶囊组」右边缘 ↔ 聊天栏右框 的距离：稿 vs 真机（跨套）。

判据：稿里指标组应**贴紧聊天栏右框**（F-13 实测量到 10dp）；真机若因 flex 分配留白则会「远离右框」。
"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image      # noqa: E402
import pi                  # noqa: E402

REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
D = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\06-flat\r2fix2'
S = 2.5
OFF = 31


def pane_right(img, y, x0, x1, th=245):
    """在 y 行从右往左找聊天栏右框（首个非白像素）。返回 x。"""
    px = img.load()
    for x in range(x1, x0, -1):
        r, g, b = px[x, y][:3]
        if not (r > th and g > th and b > th):
            return x
    return None


def chips_right(img, y0, y1, x0, x1, bg, tol=12):
    """找与背景色 bg 匹配的“胶囊”像素的最大 x（即最后一颗胶囊右边缘）。"""
    px = img.load()
    best = None
    for x in range(x1, x0, -1):
        for y in range(y0, y1):
            c = px[x, y][:3]
            if max(abs(c[i] - bg[i]) for i in range(3)) <= tol:
                best = x
                break
        if best:
            return best
    return None


def spec_soft(n):
    s = pi.spec(n)
    return s['accentSoft']


print('| 套 | 稿 胶囊组右缘 | 稿 聊天栏右框 | 稿 间距(dp) |')
print('|---|---|---|---|')
for n in (1, 2, 4, 6, 7, 8, 12, 16, 21):
    sid = pi.spec(n)['id']
    p = os.path.join(REND, '%s_tablet_wide_4pane.png' % sid)
    if not os.path.exists(p):
        continue
    im = Image.open(p).convert('RGB')
    soft = spec_soft(n)
    cr = chips_right(im, 48, 76, 400, 980, soft)
    pr = pane_right(im, 200, 300, 1100)      # 聊天栏右框（取 y=200 消息区）
    print('| %02d %s | %s | %s | %s |' % (n, sid, cr, pr, '—' if (cr is None or pr is None) else pr - cr))

print()
dev = Image.open(os.path.join(D, 'wide_4pane.png')).convert('RGB')
softd = spec_soft(6)
# 真机：dp→px（×2.5 + 31dp 状态栏偏移）
crd = chips_right(dev, int((48 + OFF) * S), int((76 + OFF) * S), int(360 * S), int(985 * S), softd, tol=14)
prd = pane_right(dev, int((200 + OFF) * S), int(300 * S), int(1150 * S))
print('真机 06：胶囊组右缘 x=%s（%.1fdp）  聊天栏右框 x=%s（%.1fdp）  间距=%.1fdp'
      % (crd, crd / S if crd else -1, prd, prd / S if prd else -1,
         (prd - crd) / S if (crd and prd) else -1))
