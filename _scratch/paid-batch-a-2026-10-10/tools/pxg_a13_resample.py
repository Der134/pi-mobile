# -*- coding: utf-8 -*-
"""PXG（A13 继续·回基线）：v1.2.30 上重拍 7 套候选主题 × 2 布局（4pane / engine），供逐元素复核。"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pxg.txt'
THEMES = [(4, 'neubrutalism'), (14, 'dense'), (15, 'organic'), (18, 'aurora'), (1, 'bento'),
          (6, 'flat'), (7, 'dimensional'), (16, 'memphis'), (17, 'vaporwave'), (20, 'skeuomorphic')]


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def open_picker():
    pi.tap(95, 772, 1.6)
    for nd, b in dn('pxg_nav'):
        if b.startswith('外观') and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.6)
            break
    time.sleep(0.9)
    for nd, b in dn('pxg_nav2'):
        if '选择主题' in b and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return True
    return False


def pick(num):
    want = '%02d ' % num
    for i in range(5):
        for nd, b in dn('pxg_p%d' % i):
            if nd is not None and b.startswith(want):
                pi.tap(nd['cx'], nd['cy'], 2.2)
                return b[:24]
        pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.7)
    return None


def close():
    for nd, b in dn('pxg_close'):
        if b == '关闭' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.4)
            return True
    return False


L = []
L.append('=== PXG %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
L.append('版本 = %s' % pi.sh('dumpsys', 'package', 'com.pipocket.pipoc').split('versionName=')[1].split('\n')[0].strip())

for num, tid in THEMES:
    if not open_picker():
        L.append('%2d %-13s picker 打不开' % (num, tid))
        continue
    got = pick(num)
    time.sleep(1.3)
    close()
    pi.tap(95, 616, 2.2)          # 聊天（4 窗格）
    time.sleep(1.6)
    img4 = pi.shot('a13f_%s_4pane' % tid)
    pi.tap(95, 310, 2.2)          # 引擎
    time.sleep(1.6)
    imge = pi.shot('a13g_%s_engine' % tid)
    L.append('%2d %-13s 卡片=%r；4pane %s 非白=%.4f；engine %s 非白=%.4f'
             % (num, tid, got, img4.size, pi.nonwhite(img4), imge.size, pi.nonwhite(imge)))

# 收尾回 21 + 浅色
if open_picker():
    for nd, b in dn('pxg_seg'):
        if b == '浅色' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.3)
            break
    pick(21)
    time.sleep(1.2)
    close()
pi.rotate('landscape')
pi.restore_rotation()
L.append('收尾 accel=%s' % pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:1600])
