# -*- coding: utf-8 -*-
"""PV9（v1.2.28 终验）：切 18 aurora 截图 → 用**增量向量**对稿（边缘 − 局部背景），判据 Δ≤10；
顺带核主键绿晕与 04/15 徽标不回归。"""
import io
import sys
import time

import tp
import pi

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pv9.txt'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders\aurora_tablet_wide_4pane.png'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def h(c):
    return '#%02X%02X%02X' % c


def vdist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def open_picker(prefix):
    pi.tap(95, 772, 1.6)
    for nd, b in dn(prefix + '_nav'):
        if b.startswith('外观') and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.6)
            break
    time.sleep(0.9)
    for nd, b in dn(prefix + '_nav2'):
        if '选择主题' in b and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return True
    return False


def pick(num, prefix):
    want = '%02d ' % num
    for i in range(5):
        for nd, b in dn('%s_p%d' % (prefix, i)):
            if nd is not None and b.startswith(want):
                pi.tap(nd['cx'], nd['cy'], 2.2)
                return True
        pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.7)
    return False


def close(prefix):
    for nd, b in dn(prefix + '_close'):
        if b == '关闭' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.4)
            return True
    return False


def tap_seg(label, prefix):
    for nd, b in dn(prefix + '_seg'):
        if b == label and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.3)
            return True
    return False


L = []
L.append('=== PV9 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
L.append('版本 = %s' % pi.sh('dumpsys', 'package', 'com.pipocket.pipoc').split('versionName=')[1].split('\n')[0].strip())

# 18 aurora
if open_picker('pv9'):
    pick(18, 'pv9')
    time.sleep(1.3)
    close('pv9')
pi.tap(95, 616, 2.4)
time.sleep(1.8)
img, _ = tp.shot('a13v5_aurora_4pane')
im = img.convert('RGB')
best, by = -1e9, None
for y in range(330, 470):
    r, g, b = im.getpixel((500, y))
    t = (g + b) / 2 - r
    if t > best:
        best, by = t, y

ren = p3_to_srgb(REN).convert('RGB')
# 局部背景：设备取卡缘上方 34px；稿取卡缘上方 34px（避开稿的下一元素）
dev_bg = im.getpixel((500, by - 34))
ren_bg = ren.getpixel((200, 112 - 34))
dev_edge = im.getpixel((500, by - 1))
ren_edge = ren.getpixel((200, 111))
di = tuple(a - b for a, b in zip(dev_edge, dev_bg))
ri = tuple(a - b for a, b in zip(ren_edge, ren_bg))
L.append('设备卡缘 y=%s' % by)
L.append('  设备：背景 %s → 边缘 %s，增量 %s' % (h(dev_bg), h(dev_edge), di))
L.append('  稿  ：背景 %s → 边缘 %s，增量 %s' % (h(ren_bg), h(ren_edge), ri))
L.append('  增量向量 Δ = %.1f（判据 ≤10）%s' % (vdist(di, ri), '  ✓ PASS' if vdist(di, ri) <= 10 else '  ✗ FAIL'))
# 主键绿晕：找绿键（G 高）并量其上方
gy = None
for y in range(1500, 1700):
    r, g, b = im.getpixel((2600, y))
    if g > 200 and r < 150:
        gy = y
        break
if gy:
    L.append('主键上缘 y=%s：上方 %s → %s（增量 %s）' % (gy, h(im.getpixel((2600, gy - 12))),
                                                  h(im.getpixel((2600, gy - 1))),
                                                  tuple(a - b for a, b in zip(im.getpixel((2600, gy - 1)),
                                                                             im.getpixel((2600, gy - 12))))))
# 04/15 徽标不回归（截图后目视 + 主色）
for num, tid in ((4, 'neubrutalism'), (15, 'organic')):
    if open_picker('pv9b'):
        pick(num, 'pv9b')
        time.sleep(1.2)
        close('pv9b')
    pi.tap(95, 310, 2.4)
    time.sleep(1.6)
    im2, _ = tp.shot('a13v5_%s_engine' % tid)
    c = im2.convert('RGB')
    from collections import Counter
    cnt = Counter()
    for x in range(40, 230):
        for y in range(120, 400):
            px = c.getpixel((x, y))
            cnt[(px[0] // 8 * 8, px[1] // 8 * 8, px[2] // 8 * 8)] += 1
    top = [(h(k), n) for k, n in cnt.most_common(3)]
    L.append('%s π logo 区众数 = %s' % (tid, top))

# 收尾 21 + 浅色
if open_picker('pv9c'):
    tap_seg('浅色', 'pv9c')
    pick(21, 'pv9c')
    time.sleep(1.2)
    close('pv9c')
pi.rotate('landscape')
pi.restore_rotation()
L.append('收尾 accel=%s' % pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
