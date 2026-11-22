# -*- coding: utf-8 -*-
"""标定：用本轮真机截图 th_sheet_s0.png 找出主题卡「色块行」的真实 y（不接设备）。

做法：对卡 01（box 303,753,1056,958）逐行扫描，统计与卡底同色的像素占比，
找出第一条「存在 ≥3 个与卡底不同色的小方块」的行 —— 那就是 4 个 swatch 所在行。
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rh  # noqa: E402
from PIL import Image  # noqa: E402

P = os.path.join(rh.REG, 'shots', 'th_sheet_s0.png')
img = Image.open(P).convert('RGB')
W, H = img.size
print('image', img.size)
px = img.load()
boxes = {1: (303, 753, 1056, 958), 3: (303, 983, 1056, 1188), 5: (303, 1213, 1056, 1418),
         21: (303, 3131, 1056, 3160), 22: (1081, 3131, 1833, 3160)}
for num, (x1, y1, x2, y2) in sorted(boxes.items()):
    y2c = min(y2, H - 1)
    base = px[x2 - 20, y2c - 20]
    print('--- 卡 %02d box=%s 卡底(参考)=%s ---' % (num, (x1, y1, x2, y2), base))
    for y in range(max(y1, 0), y2c):
        row = [px[x, y] for x in range(x1 + 5, min(x2 - 5, W))]
        diff = sum(1 for c in row if max(abs(c[i] - base[i]) for i in range(3)) > 12)
        if diff >= 20:
            print('   y=%4d（卡内偏移 %3d） 与卡底不同色像素=%d' % (y, y - y1, diff))
