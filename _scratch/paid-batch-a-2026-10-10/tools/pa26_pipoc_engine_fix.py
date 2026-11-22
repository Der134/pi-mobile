# -*- coding: utf-8 -*-
"""PA26：修 21（pipoc）在宽布局引擎页的截图 —— 校验「浅色」是否真的生效，并打印分段控件的选中态属性。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa26.txt'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def open_picker():
    pi.tap(95, 772, 1.6)
    for nd, b in dn('pa26_nav'):
        if b.startswith('外观') and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.6)
            break
    time.sleep(0.9)
    for nd, b in dn('pa26_nav2'):
        if '选择主题' in b and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return True
    return False


def seg_nodes(tag):
    out = []
    for nd, b in dn(tag):
        if b in ('浅色', '深色', '跟随系统') and nd is not None:
            keep = {k: nd.get(k) for k in ('checked', 'selected', 'clickable', 'box')}
            out.append((b, keep))
    return out


def tap_seg(label):
    for nd, b in dn('pa26_seg'):
        if b == label and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.5)
            return list(nd['box'])
    return None


def pick(num):
    want = '%02d ' % num
    for i in range(5):
        for nd, b in dn('pa26_p%d' % i):
            if nd is not None and b.startswith(want):
                pi.tap(nd['cx'], nd['cy'], 2.2)
                return b[:26]
        pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.7)
    return None


def close():
    for nd, b in dn('pa26_close'):
        if b == '关闭' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.4)
            return True
    return False


def shoot_engine(tag):
    pi.tap(95, 310, 2.4)
    time.sleep(1.8)
    img, _ = tp.shot(tag)
    rail = img.convert('RGB').getpixel((60, int(img.height * 0.5)))
    return img, rail, pi.nonwhite(img)


L = []
L.append('=== PA26 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

for attempt in (1, 2):
    if not open_picker():
        L.append('第%d 次：picker 打不开' % attempt)
        break
    L.append('第%d 次：分段控件节点 = %s' % (attempt, seg_nodes('pa26_seg%d' % attempt)))
    if attempt == 2:
        L.append('   先点深色 -> %s，再点浅色 -> %s' % (tap_seg('深色'), tap_seg('浅色')))
    else:
        L.append('   点浅色 -> %s' % (tap_seg('浅色'),))
    L.append('   卡片 = %r' % (pick(21),))
    time.sleep(1.3)
    close()
    img, rail, nw = shoot_engine('pa26_engine_21_try%d' % attempt)
    L.append('   截图：rail=%s 非白=%.4f（浅色应 ≈(250,249,245)）' % (rail, nw))
    if rail[0] > 200:
        io.open(r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots\a13e_pipoc_engine.png',
                'wb').write(open(r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots\pa26_engine_21_try%d.png' % attempt, 'rb').read())
        L.append('   ⇒ 已用第 %d 次结果覆盖 a13e_pipoc_engine.png' % attempt)
        break

# 收尾 21+浅色
if open_picker():
    tap_seg('浅色')
    pick(21)
    time.sleep(1.0)
    close()
pi.rotate('landscape')
pi.restore_rotation()
L.append('收尾 accel=%s' % pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
