# -*- coding: utf-8 -*-
"""PA24（A13 抽样·第二张平板布局）：22 套主题各截一张「平板宽布局·引擎页」真机图。
流程要点（本轮修正）：官方主题（21/22）**先选亮度分段再点卡片**（21→浅色、22→深色）。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa24.txt'
THEMES = [(1, 'bento'), (2, 'swiss'), (3, 'glass'), (4, 'neubrutalism'), (5, 'exaggerated'),
          (6, 'flat'), (7, 'dimensional'), (8, 'softui'), (9, 'oled'), (10, 'hero'),
          (11, 'feature'), (12, 'story'), (13, 'executive'), (14, 'dense'), (15, 'organic'),
          (16, 'memphis'), (17, 'vaporwave'), (18, 'aurora'), (19, 'brutalism'), (20, 'skeuomorphic'),
          (21, 'pipoc'), (22, 'pipog')]
BRIGHT = {21: '浅色', 22: '深色'}


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def open_picker():
    pi.tap(95, 772, 1.6)
    for nd, b in dn('pa24_nav'):
        if b.startswith('外观') and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.6)
            break
    time.sleep(0.9)
    for nd, b in dn('pa24_nav2'):
        if '选择主题' in b and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return True
    return False


def tap_seg(label):
    for nd, b in dn('pa24_seg'):
        if b == label and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.3)
            return True
    return False


def pick(num):
    want = '%02d ' % num
    for i in range(5):
        for nd, b in dn('pa24_p%d' % i):
            if nd is not None and b.startswith(want):
                pi.tap(nd['cx'], nd['cy'], 2.2)
                return b[:26]
        pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.7)
    return None


def close():
    for nd, b in dn('pa24_close'):
        if b == '关闭' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.4)
            return True
    return False


L = []
L.append('=== PA24 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
ok = 0
for num, tid in THEMES:
    if not open_picker():
        L.append('%2d %-13s picker 打不开' % (num, tid))
        continue
    if num in BRIGHT:
        L.append('   (%d 先选亮度 %s -> %s)' % (num, BRIGHT[num], tap_seg(BRIGHT[num])))
    got = pick(num)
    time.sleep(1.2)
    close()
    pi.tap(95, 310, 2.4)          # rail 引擎
    time.sleep(1.8)
    img, _ = tp.shot('a13e_%s_engine' % tid)
    nw = pi.nonwhite(img)
    canvas = img.convert('RGB').getpixel((int(img.width * 0.5), int(img.height * 0.62)))
    L.append('%2d %-13s 卡片=%r 尺寸=%s 非白=%.4f 中栏画布=%s' % (num, tid, got, img.size, nw, canvas))
    if got and img.size == (3200, 2136) and nw > 0.02:
        ok += 1
L.append('成功截图 %d / %d' % (ok, len(THEMES)))

# 收尾：21 + 浅色；恢复自动旋转
if open_picker():
    tap_seg('浅色')
    pick(21)
    time.sleep(1.0)
    close()
pi.rotate('landscape')
pi.restore_rotation()
L.append('收尾：21+浅色；accel=%s' % pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
