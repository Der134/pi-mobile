# -*- coding: utf-8 -*-
"""PV8：v1.2.27 对稿判据复核 —— 设备与稿「卡缘外同一相对距离」的 Δ（判据 ≤10）。"""
import io
import sys
import time

import tp
import pi

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pv8.txt'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders\aurora_tablet_wide_4pane.png'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def h(c):
    return '#%02X%02X%02X' % c


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


L = []
L.append('=== PV8 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

# 切 18 aurora
pi.tap(95, 772, 1.6)
for nd, b in dn('pv8_nav'):
    if b.startswith('外观') and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.6)
        break
time.sleep(0.9)
for nd, b in dn('pv8_nav2'):
    if '选择主题' in b and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.8)
        break
for i in range(5):
    hit = None
    for nd, b in dn('pv8_p%d' % i):
        if nd is not None and b.startswith('18 '):
            hit = nd
            break
    if hit is not None:
        pi.tap(hit['cx'], hit['cy'], 2.2)
        break
    pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
    time.sleep(0.7)
time.sleep(1.3)
for nd, b in dn('pv8_close'):
    if b == '关闭' and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.4)
        break
pi.tap(95, 616, 2.4)
time.sleep(1.8)
img, _ = tp.shot('a13v4_aurora_4pane')
im = img.convert('RGB')

# 设备：找会话卡上缘
best, by = -1e9, None
for y in range(330, 470):
    r, g, b = im.getpixel((500, y))
    t = (g + b) / 2 - r
    if t > best:
        best, by = t, y
ren = p3_to_srgb(REN).convert('RGB')
# 稿：会话卡上缘（已知 y=112，x=200）
L.append('设备卡缘 y=%s；稿卡缘 y=112（x=200）' % by)
L.append('距卡缘  设备(x=500)  稿(x=200)   Δ')
tot = []
for d in (0, 2, 4, 6, 8, 10, 12, 14):
    cd = im.getpixel((500, by - 1 - d))
    cr = ren.getpixel((200, 112 - 1 - d))
    dd = dist(cd, cr)
    tot.append(dd)
    L.append('  %2dpx   %s   %s   %.0f%s' % (d, h(cd), h(cr), dd, '  ✓≤10' if dd <= 10 else ''))
L.append('Δ 中位 %.0f；Δ≤10 的采样点 %d/%d' % (sorted(tot)[len(tot) // 2], sum(1 for x in tot if x <= 10), len(tot)))

# 主键：设备找绿键下缘，量其下方 14px 是否有绿晕
L.append('主键（连通性自检）下方扫描 x=2600：')
for y in range(1586, 1616, 3):
    L.append('   y=%4d %s' % (y, h(im.getpixel((2600, y)))))

# 收尾回 21+浅色
pi.tap(95, 772, 1.6)
time.sleep(0.8)
for nd, b in dn('pv8_nav3'):
    if b.startswith('外观') and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.6)
        break
time.sleep(0.9)
for nd, b in dn('pv8_nav4'):
    if '选择主题' in b and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.8)
        break
for nd, b in dn('pv8_seg'):
    if b == '浅色' and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.2)
        break
for i in range(5):
    hit = None
    for nd, b in dn('pv8_r%d' % i):
        if nd is not None and b.startswith('21 '):
            hit = nd
            break
    if hit is not None:
        pi.tap(hit['cx'], hit['cy'], 2.0)
        break
    pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
    time.sleep(0.7)
time.sleep(1.2)
for nd, b in dn('pv8_close2'):
    if b == '关闭' and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.4)
        break
pi.rotate('landscape')
pi.restore_rotation()
L.append('收尾 accel=%s' % pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
