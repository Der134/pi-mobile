# -*- coding: utf-8 -*-
"""PV7：v1.2.26（强晕）判定实验 —— 切到 18 aurora 截图，量卡缘上方光晕；并与稿同一相对位置对比。"""
import io
import sys
import time

import tp
import pi

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image  # noqa

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pv7.txt'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def h(c):
    return '#%02X%02X%02X' % c


L = []
L.append('=== PV7 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

# 切 18 aurora
pi.tap(95, 772, 1.6)
for nd, b in dn('pv7_nav'):
    if b.startswith('外观') and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.6)
        break
time.sleep(0.9)
for nd, b in dn('pv7_nav2'):
    if '选择主题' in b and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.8)
        break
for i in range(5):
    hit = None
    for nd, b in dn('pv7_p%d' % i):
        if nd is not None and b.startswith('18 '):
            hit = nd
            break
    if hit is not None:
        pi.tap(hit['cx'], hit['cy'], 2.2)
        break
    pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
    time.sleep(0.7)
time.sleep(1.3)
for nd, b in dn('pv7_close'):
    if b == '关闭' and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.4)
        break
pi.tap(95, 616, 2.4)
time.sleep(1.8)
img, _ = tp.shot('a13v3_aurora_4pane')
im = img.convert('RGB')
L.append('版本 = %s；尺寸 = %s；非白 = %.4f' % (
    pi.sh('dumpsys', 'package', 'com.pipocket.pipoc').split('versionName=')[1].split('\n')[0].strip(),
    im.size, pi.nonwhite(img)))

# 找会话卡上缘（青度跳变）并打印其上方 40px
best, by = -1e9, None
for y in range(330, 470):
    r, g, b = im.getpixel((500, y))
    t = (g + b) / 2 - r
    if t > best:
        best, by = t, y
L.append('会话卡上缘定位 y=%s（青度 %.0f）；上方色带：' % (by, best))
for y in range(by - 40, by + 2, 2):
    L.append('   y=%3d %s' % (y, h(im.getpixel((500, y)))))

# 引擎栏主键下缘（绿键）
L.append('引擎栏主键区域（x=2600, y=1560..1620）：')
for y in range(1560, 1621, 4):
    L.append('   y=%4d %s' % (y, h(im.getpixel((2600, y)))))

# 收尾回 21
pi.tap(95, 772, 1.6)
time.sleep(0.8)
for nd, b in dn('pv7_nav3'):
    if b.startswith('外观') and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.6)
        break
time.sleep(0.9)
for nd, b in dn('pv7_nav4'):
    if '选择主题' in b and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.8)
        break
for nd, b in dn('pv7_seg'):
    if b == '浅色' and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.2)
        break
for i in range(5):
    hit = None
    for nd, b in dn('pv7_r%d' % i):
        if nd is not None and b.startswith('21 '):
            hit = nd
            break
    if hit is not None:
        pi.tap(hit['cx'], hit['cy'], 2.0)
        break
    pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
    time.sleep(0.7)
time.sleep(1.2)
for nd, b in dn('pv7_close2'):
    if b == '关闭' and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.4)
        break
pi.rotate('landscape')
pi.restore_rotation()
L.append('收尾 accel=%s' % pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
