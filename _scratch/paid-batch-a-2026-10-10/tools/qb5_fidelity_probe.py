# -*- coding: utf-8 -*-
"""QB5：决定性微测 —— 取「已知代码常量的实心区域」像素，判断渲染/截图是否忠实：
 ① 04 的 π logo（代码 #FFDC33）② 04 遥测三格远离文字的实心点（代码 #FCDC30/#00E4E8/#FC54C8）
 ③ 对照：pipoc 的 π logo（代码 #E87048 一档）。"""
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image  # noqa

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'


def h(c):
    return '#%02X%02X%02X' % c


def cluster(im, x0, y0, x1, y1, q=1):
    """区域内出现最多的**精确色**（q=1 不量化）Top3。"""
    cnt = {}
    for y in range(y0, y1):
        for x in range(x0, x1):
            c = im.getpixel((x, y))
            k = (c[0] // q * q, c[1] // q * q, c[2] // q * q)
            cnt[k] = cnt.get(k, 0) + 1
    return [(h(k), v) for k, v in sorted(cnt.items(), key=lambda kv: -kv[1])[:3]]


for tag, box, note in [
    ('a13h_neubrutalism_engine', (60, 130, 150, 220), '04 π logo（代码 #FFDC33）'),
    ('a13h_neubrutalism_engine', (200, 150, 380, 190), '04 遥测格1 上部实心（代码 #FCDC30）'),
    ('a13h_neubrutalism_engine', (200, 280, 380, 310), '04 遥测格1 下部实心'),
    ('a13h_bento_engine', (400, 160, 700, 300), '01 hero 实心（代码 accent #0054D8）'),
    ('a13g_pipoc_engine', (60, 130, 150, 220), '21 π logo（代码 #E87048 一档，对照）'),
]:
    try:
        im = Image.open('%s\\%s.png' % (SHOTS, tag)).convert('RGB')
    except Exception as e:
        print('%-42s 缺图 %s' % (note, e))
        continue
    print('%-42s %s' % (note, cluster(im, *box)))
