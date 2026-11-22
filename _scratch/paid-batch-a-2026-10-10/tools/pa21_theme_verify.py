# -*- coding: utf-8 -*-
"""PA21：复核可疑主题（22 pipog / 20 skeuomorphic）是否真的应用 —— 切主题后读画布像素并与 theme_specs 里的 canvas 对照。"""
import io
import re
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa21.txt'
SPECS = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def spec_canvas():
    s = io.open(SPECS, encoding='utf-8').read()
    out = {}
    for m in re.finditer(r"id: '([^']+)',\s*\n\s*num: (\d+),(.*?)canvas: 0x([0-9A-Fa-f]{8})", s, re.S):
        out[int(m.group(2))] = (m.group(1), m.group(4))
    return out


def open_picker():
    pi.tap(95, 772, 1.6)
    for nd, b in dn('pa21_nav'):
        if b.startswith('外观') and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.6)
            break
    time.sleep(1.0)
    for nd, b in dn('pa21_nav2'):
        if '选择主题' in b and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return True
    return False


def pick(num):
    want = '%02d ' % num
    for i in range(5):
        for nd, b in dn('pa21_pick%d' % i):
            if nd is not None and b.startswith(want):
                pi.tap(nd['cx'], nd['cy'], 2.5)
                return (list(nd['box']), b[:34])
        pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.8)
    return None


def canvas_px(img):
    return img.convert('RGB').getpixel((int(img.width * 0.5), int(img.height * 0.62)))


L = []
L.append('=== PA21 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
specs = spec_canvas()

for num in (22, 20, 21):
    if not open_picker():
        L.append('%d picker 打不开' % num)
        continue
    got = pick(num)
    time.sleep(1.5)
    for nd, b in dn('pa21_close'):
        if b == '关闭' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.5)
            break
    pi.tap(95, 616, 2.5)
    time.sleep(2.0)
    img, p = tp.shot('a13_%s_4pane_v2' % specs.get(num, ('x', ''))[0])
    px = canvas_px(img)
    tid, canvas = specs.get(num, ('?', '?'))
    exp = tuple(int(canvas[i:i + 2], 16) for i in (2, 4, 6))   # 0xAARRGGBB → (R,G,B)
    L.append('%2d %-13s 卡片=%r 画布像素=%s 期望 canvas=%s 非白=%.4f' % (
        num, tid, got, px, exp, pi.nonwhite(img)))
L.append('accel=%s' % pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
