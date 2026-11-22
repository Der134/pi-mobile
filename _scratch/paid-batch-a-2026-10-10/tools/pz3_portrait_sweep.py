# -*- coding: utf-8 -*-
"""PZ3：竖屏抽样 —— 22 套主题各截一张 `a13p_<id>_portrait.png`（2136×3200），与稿 `<id>_tablet_portrait.png` 比。
官方主题（21/22）按 AGENTS §5.3 ⑤ 先选亮度再点卡片。收尾切回横屏 + 主题 21。"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pz3.txt'
THEMES = [(1, 'bento'), (2, 'swiss'), (3, 'glass'), (4, 'neubrutalism'), (5, 'exaggerated'),
          (6, 'flat'), (7, 'dimensional'), (8, 'softui'), (9, 'oled'), (10, 'hero'),
          (11, 'feature'), (12, 'story'), (13, 'executive'), (14, 'dense'), (15, 'organic'),
          (16, 'memphis'), (17, 'vaporwave'), (18, 'aurora'), (19, 'brutalism'), (20, 'skeuomorphic'),
          (21, 'pipoc'), (22, 'pipog')]
BRIGHT = {21: '浅色', 22: '深色'}


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def tap_exact(text, tag, min_y=0):
    for nd, b in dn(tag):
        if nd is not None and b.strip() == text and nd.get('clickable') == 'true' and nd['box'][1] >= min_y:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return list(nd['box'])
    return None


def find_scroll(text, tag, tries=4, dy=650):
    """在视口内找文本并点；找不到就向上滚动再找（设置页较长，入口可能在折叠下方）。"""
    for i in range(tries):
        hit = tap_exact(text, tag + str(i))
        if hit is not None:
            return hit
        pi.swipe(1070, 2300, 1070, 2300 - dy, 300, 1.0)
        time.sleep(0.9)
    return None


def open_picker():
    # 若已有选择器开着（上一次迭代残留/标定残留），先关掉，否则 rail 点不动
    tap_exact('关闭', 'pz3_pre_close')
    time.sleep(1.0)
    if find_scroll('选择主题', 'pz3_sel_direct', tries=2) is not None:
        return True
    tap_exact('设置', 'pz3_set')
    time.sleep(1.5)
    if find_scroll('选择主题', 'pz3_sel') is not None:
        return True
    # 兜底：可能停在别的 rail 页 ⇒ 回设置再滚
    tap_exact('设置', 'pz3_set2')
    time.sleep(1.5)
    return find_scroll('选择主题', 'pz3_sel2') is not None


def pick(num):
    want = '%02d ' % num
    for i in range(5):
        for nd, b in dn('pz3_p%d' % i):
            if nd is not None and b.startswith(want):
                pi.tap(nd['cx'], nd['cy'], 2.2)
                return b[:26]
        pi.swipe(1070, 2500, 1070, 1400, 300, 1.0)
        time.sleep(0.8)
    return None


def close():
    return tap_exact('关闭', 'pz3_close') is not None


L = []
L.append('=== PZ3 竖屏抽样 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
for _ in range(4):
    if pi.shot_size() == (2136, 3200):
        break
    pi.rotate('portrait')
    time.sleep(1.5)
L.append('尺寸 = %s；版本 = %s' % (pi.shot_size(),
                              pi.sh('dumpsys', 'package', 'com.pipocket.pipoc').split('versionName=')[1].split('\n')[0].strip()))
ok = 0
for num, tid in THEMES:
    if not open_picker():
        L.append('%2d %-13s picker 打不开' % (num, tid))
        continue
    if num in BRIGHT:
        tap_exact(BRIGHT[num], 'pz3_seg')
    got = pick(num)
    time.sleep(1.2)
    close()
    tap_exact('聊天', 'pz3_chat')
    time.sleep(1.6)
    img = pi.shot('a13p_%s_portrait' % tid)
    nw = pi.nonwhite(img)
    L.append('%2d %-13s 卡片=%r 尺寸=%s 非白=%.4f' % (num, tid, got, img.size, nw))
    if got and img.size == (2136, 3200) and nw > 0.02:
        ok += 1
L.append('成功截图 %d / %d' % (ok, len(THEMES)))

# 收尾：回横屏 + 主题 21（浅色）
pi.rotate('landscape')
time.sleep(1.5)
if open_picker():
    tap_exact('浅色', 'pz3_seg2')
    pick(21)
    time.sleep(1.2)
    close()
pi.restore_rotation()
L.append('收尾 accel=%s' % pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:1800])
