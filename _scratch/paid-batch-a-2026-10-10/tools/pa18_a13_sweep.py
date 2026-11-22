# -*- coding: utf-8 -*-
"""PA18（A13 第三期分层抽样·设备侧）：对 22 套主题各截一张「平板四窗格」真机图。
抽样口径：布局固定 = tablet_wide_4pane（平板主布局），主题全覆盖（22/22）。
收尾：还原扫描前的主题 + 自动旋转。"""
import io
import re
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa18.txt'
SHOTS = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots'
THEMES = [(1, 'bento'), (2, 'swiss'), (3, 'glass'), (4, 'neubrutalism'), (5, 'exaggerated'),
          (6, 'flat'), (7, 'dimensional'), (8, 'softui'), (9, 'oled'), (10, 'hero'),
          (11, 'feature'), (12, 'story'), (13, 'executive'), (14, 'dense'), (15, 'organic'),
          (16, 'memphis'), (17, 'vaporwave'), (18, 'aurora'), (19, 'brutalism'), (20, 'skeuomorphic'),
          (21, 'pipoc'), (22, 'pipog')]


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def open_picker():
    pi.tap(95, 772, 1.6)                                   # rail 设置
    for nd, b in dn('pa18_nav'):
        if b.startswith('外观') and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.6)
            break
    time.sleep(1.0)
    for nd, b in dn('pa18_nav2'):
        if '选择主题' in b and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return True
    return False


def pick(num):
    """在 picker 里找到「NN 」开头的卡片并点；必要时滚动。"""
    want = '%02d ' % num
    for i in range(4):
        for nd, b in dn('pa18_pick%d' % i):
            if nd is not None and b.startswith(want):
                pi.tap(nd['cx'], nd['cy'], 2.0)
                return b[:30]
        pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.8)
    return None


def current_theme():
    """读外观页「当前」主题文本（用于收尾还原）。"""
    pi.tap(95, 772, 1.6)
    for nd, b in dn('pa18_cur'):
        if '当前' in b and ('主题' in b or re.search(r'\d\d', b)):
            return b[:60]
    return '?'


L = []
L.append('=== PA18 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
L.append('扫描前主题线索 = %r' % current_theme())

ok = 0
for num, tid in THEMES:
    if not open_picker():
        L.append('%2d %-13s picker 打不开' % (num, tid))
        continue
    got = pick(num)
    time.sleep(1.2)
    # 关闭 picker（应用内「关闭」）
    for nd, b in dn('pa18_close'):
        if b == '关闭' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.2)
            break
    pi.tap(95, 616, 2.2)                                   # rail 聊天（四窗格）
    time.sleep(1.6)
    img, p = tp.shot('a13_%s_4pane' % tid)
    nw = pi.nonwhite(img)
    L.append('%2d %-13s 卡片=%r 尺寸=%s 非白=%.4f' % (num, tid, got, img.size, nw))
    if got and img.size == (3200, 2136) and nw > 0.02:
        ok += 1
L.append('成功截图 %d / %d' % (ok, len(THEMES)))

# 收尾：还原到 21（PiPoC，历史默认）+ 自动旋转
if open_picker():
    pick(21)
    time.sleep(1.0)
    for nd, b in dn('pa18_close2'):
        if b == '关闭' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.2)
            break
L.append('收尾已切回 21')
pi.rotate('landscape')
pi.restore_rotation()
L.append('accel=%s' % pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
