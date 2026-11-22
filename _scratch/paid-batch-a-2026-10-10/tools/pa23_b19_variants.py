# -*- coding: utf-8 -*-
"""PA23：B19 取证 —— 用正确流程（先选亮度 → 再点卡片）渲染「无设计稿」的两个变体：
22 亮变体（pipog + 浅色）与 21 暗变体（pipoc + 深色），并给出可判据数据（不白屏 / brand 单色语义在场 / 对比度）。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa23.txt'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def open_picker():
    pi.tap(95, 772, 1.6)
    for nd, b in dn('pa23_nav'):
        if b.startswith('外观') and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.6)
            break
    time.sleep(1.0)
    for nd, b in dn('pa23_nav2'):
        if '选择主题' in b and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return True
    return False


def tap_seg(label):
    for nd, b in dn('pa23_seg'):
        if b == label and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.4)
            return list(nd['box'])
    return None


def pick(num):
    want = '%02d ' % num
    for i in range(5):
        for nd, b in dn('pa23_p%d' % i):
            if nd is not None and b.startswith(want):
                pi.tap(nd['cx'], nd['cy'], 2.2)
                return b[:30]
        pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.8)
    return None


def close():
    for nd, b in dn('pa23_close'):
        if b == '关闭' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.5)
            return True
    return False


def measure(tag):
    pi.tap(95, 616, 2.4)
    time.sleep(1.8)
    img, _ = tp.shot(tag)
    rgb = img.convert('RGB')
    canvas = rgb.getpixel((int(img.width * 0.5), int(img.height * 0.62)))
    rail = rgb.getpixel((60, int(img.height * 0.5)))
    # brand 单色语义：画面里应同时出现接近 #FFFFFF 与接近 #0D0D0D 的区域
    px = rgb.resize((320, 214)).getdata()
    white = sum(1 for r, g, b in px if abs(r - 255) <= 6 and abs(g - 255) <= 6 and abs(b - 255) <= 6)
    black = sum(1 for r, g, b in px if r <= 24 and g <= 24 and b <= 24)
    return canvas, rail, pi.nonwhite(img), white, black


L = []
L.append('=== PA23 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

# 22 亮变体
if open_picker():
    L.append('① 22 + 浅色：分段=%r 卡片=%r' % (tap_seg('浅色'), None))
    L.append('   卡片 = %r' % (pick(22),))
    time.sleep(1.3)
    close()
    c, railpx, nw, w, b = measure('b19_pipog_light_4pane')
    L.append('   画布=%s rail=%s 非白=%.4f 近白像素=%d 近黑像素=%d' % (c, railpx, nw, w, b))

# 21 暗变体
if open_picker():
    L.append('② 21 + 深色：分段=%r' % (tap_seg('深色'),))
    L.append('   卡片 = %r' % (pick(21),))
    time.sleep(1.3)
    close()
    c2, rail2, nw2, w2, b2 = measure('b19_pipoc_dark_4pane')
    L.append('   画布=%s rail=%s 非白=%.4f 近白像素=%d 近黑像素=%d' % (c2, rail2, nw2, w2, b2))

# 收尾：21 + 浅色
if open_picker():
    tap_seg('浅色')
    pick(21)
    time.sleep(1.2)
    close()
c3, rail3, nw3, _, _ = measure('b19_restored_21light')
L.append('③ 收尾 21+浅色：画布=%s 非白=%.4f' % (c3, nw3))
pi.rotate('landscape')
pi.restore_rotation()
L.append('accel=%s' % pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
