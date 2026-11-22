# -*- coding: utf-8 -*-
"""PA22：验证「先选亮度再点官方卡片」是否才是 22 的正确流程（对比：只点卡片不生效）。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa22.txt'
DARK_SEG = (1010, 458)     # 「深色」分段
LIGHT_SEG = (902, 458)     # 「浅色」分段
CARD22 = (1989, 1928)      # 22 卡片中心（本轮实测 box [1613,1826,2365,2031]）


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def open_picker():
    pi.tap(95, 772, 1.6)
    for nd, b in dn('pa22_nav'):
        if b.startswith('外观') and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.6)
            break
    time.sleep(1.0)
    for nd, b in dn('pa22_nav2'):
        if '选择主题' in b and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return True
    return False


def close():
    for nd, b in dn('pa22_close'):
        if b == '关闭' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.5)
            return True
    return False


def find22():
    for i in range(5):
        for nd, b in dn('pa22_find%d' % i):
            if nd is not None and b.startswith('22 '):
                return nd
        pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.8)
    return None


def canvas_after_chat(tag):
    pi.tap(95, 616, 2.5)
    time.sleep(2.0)
    img, _ = tp.shot(tag)
    return img.convert('RGB').getpixel((int(img.width * 0.5), int(img.height * 0.62))), pi.nonwhite(img)


L = []
L.append('=== PA22 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

# ① 先选「深色」，再点 22 卡片
L.append('① 打开选择器 -> %s' % open_picker())
for nd, b in dn('pa22_seg'):
    if b == '深色' and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.5)
        L.append('   已点「深色」@%s' % (list(nd['box']),))
        break
c22 = find22()
L.append('   找到 22 卡片 = %r' % ((None if c22 is None else list(c22['box'])),))
if c22 is not None:
    pi.tap(c22['cx'], c22['cy'], 2.5)
time.sleep(1.5)
close()
px, nw = canvas_after_chat('pa22_01_dark_then_card')
L.append('   结果画布像素 = %s；非白=%.4f（期望 ≈(33,33,33) / 1.0）' % (px, nw))

# ② 对照：再只点卡片（不选亮度）
L.append('② 再开选择器 -> %s' % open_picker())
c22b = find22()
if c22b is not None:
    pi.tap(c22b['cx'], c22b['cy'], 2.5)
time.sleep(1.5)
close()
px2, nw2 = canvas_after_chat('pa22_02_card_only')
L.append('   结果画布像素 = %s；非白=%.4f' % (px2, nw2))

# ③ 收尾：切回 21（浅色）
if open_picker():
    for nd, b in dn('pa22_seg2'):
        if b == '浅色' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.2)
            break
    for i in range(5):
        found = None
        for nd, b in dn('pa22_f21_%d' % i):
            if nd is not None and b.startswith('21 '):
                found = nd
                break
        if found is not None:
            pi.tap(found['cx'], found['cy'], 2.0)
            break
        pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.7)
    time.sleep(1.2)
    close()
px3, nw3 = canvas_after_chat('pa22_03_restored21')
L.append('③ 收尾回 21：画布 = %s；非白=%.4f' % (px3, nw3))
pi.rotate('landscape')
pi.restore_rotation()
L.append('accel=%s' % pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
