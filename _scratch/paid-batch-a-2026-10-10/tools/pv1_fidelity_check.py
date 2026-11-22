# -*- coding: utf-8 -*-
"""PV1（A13 按稿补绘真机复核）：
① 18 aurora：卡缘上方是否有青晕（对比改前「平坦画布」）；主键下方是否有绿晕。
② 04/15：π logo / 状态徽标是否 = 套内专色。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pv1.txt'
SHOTS = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def open_picker():
    pi.tap(95, 772, 1.6)
    for nd, b in dn('pv1_nav'):
        if b.startswith('外观') and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.6)
            break
    time.sleep(0.9)
    for nd, b in dn('pv1_nav2'):
        if '选择主题' in b and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return True
    return False


def pick(num):
    want = '%02d ' % num
    for i in range(5):
        for nd, b in dn('pv1_p%d' % i):
            if nd is not None and b.startswith(want):
                pi.tap(nd['cx'], nd['cy'], 2.2)
                return b[:24]
        pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.7)
    return None


def close():
    for nd, b in dn('pv1_close'):
        if b == '关闭' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.4)
            return True
    return False


def h(c):
    return '#%02X%02X%02X' % c


def shot_chat(tag):
    pi.tap(95, 616, 2.4)
    time.sleep(1.8)
    img, _ = tp.shot(tag)
    return img.convert('RGB')


def shot_engine(tag):
    pi.tap(95, 310, 2.4)
    time.sleep(1.8)
    img, _ = tp.shot(tag)
    return img.convert('RGB')


def halo_above(im, x, y0, y1, up=40):
    """在 [y0,y1) 找青度最大处作为卡上缘，打印其上方 up 像素色带。"""
    best, by = -1e9, None
    for y in range(y0, y1):
        r, g, b = im.getpixel((x, y))
        teal = (g + b) / 2.0 - r
        if teal > best:
            best, by = teal, y
    if by is None:
        return None, []
    return by, ['%4d %s' % (y, h(im.getpixel((x, y)))) for y in range(by - up, by + 2, 4)]


def most_saturated(im, box):
    x0, y0, x1, y1 = box
    best, bc = -1, None
    cnt = {}
    for y in range(y0, y1):
        for x in range(x0, x1):
            c = im.getpixel((x, y))
            k = (c[0] // 8 * 8, c[1] // 8 * 8, c[2] // 8 * 8)
            cnt[k] = cnt.get(k, 0) + 1
    for k, n in cnt.items():
        s = max(k) - min(k)
        if s > best and n >= 30:
            best, bc = s, k
    return bc, cnt.get(bc, 0)


L = []
L.append('=== PV1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
L.append('版本 = %s' % pi.sh('dumpsys', 'package', 'com.pipocket.pipoc').split('versionName=')[1].split('\n')[0].strip())

# ① aurora
if open_picker():
    L.append('18 aurora 卡片 = %r' % (pick(18),))
    time.sleep(1.3)
    close()
img = shot_chat('a13v2_aurora_4pane')
y, rows = halo_above(img, 500, 250, 340)
L.append('① aurora 会话卡上缘 y=%s，上方色带：' % y)
for r in rows:
    L.append('     ' + r)
eng = shot_engine('a13v2_aurora_engine')
L.append('   aurora 引擎栏（次批用于比对）非白=%.4f' % pi.nonwhite(eng))

# ② 04 / 15 徽标
for num, tid in ((4, 'neubrutalism'), (15, 'organic')):
    if open_picker():
        L.append('%02d %s 卡片 = %r' % (num, tid, pick(num)))
        time.sleep(1.3)
        close()
    im = shot_engine('a13v2_%s_engine' % tid)
    logo, n1 = most_saturated(im, (40, 120, 230, 400))
    badge, n2 = most_saturated(im, (2350, 90, 3160, 260))
    L.append('② %s：π logo 主色 %s（%d px）；引擎区主色 %s（%d px）' % (tid, h(logo) if logo else None, n1,
                                                                  h(badge) if badge else None, n2))

# 收尾回 21 + 浅色、恢复旋转
if open_picker():
    for nd, b in dn('pv1_restore'):
        if b == '浅色' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.3)
            break
    pick(21)
    time.sleep(1.0)
    close()
pi.rotate('landscape')
pi.restore_rotation()
L.append('收尾 accel=%s' % pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
