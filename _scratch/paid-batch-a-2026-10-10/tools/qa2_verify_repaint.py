# -*- coding: utf-8 -*-
"""QA2（按稿补绘·真机复测）：三套主题切到 18? 不 —— 切 bento(01)/neubrutalism(04)/skeuomorphic(20)，
截引擎页图，与稿（P3→sRGB）逐主色比 Δ（判据 ≤10）。收尾回主题 21。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402
from PIL import Image  # noqa: E402
import p3cmp  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\qa2.txt'
SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
THEMES = [(1, 'bento'), (4, 'neubrutalism'), (20, 'skeuomorphic')]


def h(c):
    return '#%02X%02X%02X' % c


def d(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def tap_exact(text, tag):
    for nd, b in dn(tag):
        if nd is not None and b.strip() == text and nd.get('clickable') == 'true':
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return list(nd['box'])
    return None


def find_scroll(text, tag, tries=5):
    """按当前方向选滑动坐标：竖屏 2136×3200 在内容列中部；横屏 3200×2136 在右半区中部。"""
    for i in range(tries):
        hit = tap_exact(text, tag + str(i))
        if hit is not None:
            return hit
        if pi.shot_size() == (2136, 3200):
            pi.swipe(1070, 2300, 1070, 1600, 300, 1.0)
        else:
            pi.swipe(2600, 1800, 2600, 900, 300, 1.0)
        time.sleep(0.9)
    return None


def open_picker():
    tap_exact('关闭', 'qa2_pre')
    time.sleep(0.8)
    if find_scroll('选择主题', 'qa2_sel_d', tries=2) is not None:
        return True
    for attempt in range(2):
        tap_exact('聊天', 'qa2_chat_retry')
        time.sleep(0.8)
        tap_exact('设置', 'qa2_set')
        time.sleep(1.6)
        if find_scroll('选择主题', 'qa2_sel%d' % attempt) is not None:
            return True
    return False


def pick(num):
    want = '%02d ' % num
    for i in range(5):
        for nd, b in dn('qa2_p%d' % i):
            if nd is not None and b.startswith(want):
                pi.tap(nd['cx'], nd['cy'], 2.2)
                return b[:24]
        if pi.shot_size() == (2136, 3200):
            pi.swipe(1070, 2500, 1070, 1500, 300, 1.0)
        else:
            pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.8)
    return None


def row_sat(im, y, x0, x1, step=6):
    px = [im.getpixel((x, y)) for x in range(x0, x1, step)]
    return sum(max(c) - min(c) for c in px) / len(px)


def find_strip(im, thr=55):
    """上半部（≤40% 高）内第一个连续高饱和带（≥2% 高）—— 与 QA1 口径一致。"""
    x0, x1 = int(im.width * 0.08), int(im.width * 0.95)
    run = None
    for y in range(0, int(im.height * 0.40), 2):
        s = row_sat(im, y, x0, x1)
        if s >= thr and run is None:
            run = y
        elif s < thr and run is not None:
            if y - run >= im.height * 0.02:
                return run, y
            run = None
    return (run, int(im.height * 0.40)) if run is not None else (None, None)


def top(im, y0, y1, q=4, n=4):
    cnt = {}
    for y in range(y0, y1, 2):
        for x in range(int(im.width * 0.08), int(im.width * 0.95), 3):
            c = im.getpixel((x, y))
            k = (c[0] // q * q, c[1] // q * q, c[2] // q * q)
            cnt[k] = cnt.get(k, 0) + 1
    tot = sum(cnt.values())
    return [(k, v / tot) for k, v in sorted(cnt.items(), key=lambda kv: -kv[1])[:n]]


L = []
L.append('=== QA2 三套补绘复测 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
for _ in range(4):
    if pi.shot_size() == (3200, 2136):
        break
    pi.rotate('landscape')
    time.sleep(1.5)
L.append('尺寸 = %s；版本 = %s' % (pi.shot_size(),
                              pi.sh('dumpsys', 'package', 'com.pipocket.pipoc').split('versionName=')[1].split('\n')[0].strip()))

for num, tid in THEMES:
    if not open_picker():
        L.append('%2d %-13s picker 打不开' % (num, tid))
        continue
    got = pick(num)
    time.sleep(1.2)
    tap_exact('关闭', 'qa2_close')
    time.sleep(0.6)
    tap_exact('引擎', 'qa2_eng')
    time.sleep(1.8)
    # 引擎页可能保留上次滚动位置 ⇒ 先滚回顶部，保证条带在画面顶部（否则会误测到下方的彩色卡）
    for _ in range(3):
        pi.swipe(1600, 600, 1600, 1600, 300, 0.8)
        time.sleep(0.5)
    time.sleep(1.0)
    img = pi.shot('a13h_%s_engine' % tid)
    dev = img.convert('RGB')
    ren = p3cmp.p3_to_srgb(os.path.join(REN, '%s_tablet_wide_engine.png' % tid)).convert('RGB')
    dy0, dy1 = find_strip(dev)
    ry0, ry1 = find_strip(ren)
    L.append('--- %s（卡片=%r；真机条带 %s..%s / 稿 %s..%s）---' % (tid, got, dy0, dy1, ry0, ry1))
    if dy0 is None or ry0 is None:
        L.append('   条带未检出')
        continue
    rt = top(ren, ry0, ry1)
    dt = top(dev, dy0, dy1)
    L.append('   稿 top4：%s' % ([(h(c), round(100 * s)) for c, s in rt],))
    L.append('   真机 top4：%s' % ([(h(c), round(100 * s)) for c, s in dt],))
    # 逐稿主色找真机最佳匹配
    worst = 0
    for c, s in rt:
        if s < 0.05:
            continue
        best = min((d(c, c2), c2) for c2, _ in dt)
        worst = max(worst, best[0])
        L.append('   稿 %s(%.0f%%) → 真机最近 %s  Δ=%.1f %s' % (
            h(c), s * 100, h(best[1]), best[0], '✓' if best[0] <= 10 else ''))
    L.append('   ⇒ 最大 Δ = %.1f %s' % (worst, 'PASS' if worst <= 10 else 'FAIL'))

# 收尾回 21 + 浅色
if open_picker():
    tap_exact('浅色', 'qa2_seg')
    pick(21)
    time.sleep(1.2)
    tap_exact('关闭', 'qa2_close2')
pi.rotate('landscape')
pi.restore_rotation()
L.append('收尾 accel=%s' % pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2200])
