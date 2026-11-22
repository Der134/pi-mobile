# -*- coding: utf-8 -*-
"""标定②：读 4 个色块的精确 y 与 x 起点（用卡 01 与卡 09，不接设备）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rh  # noqa: E402
from PIL import Image  # noqa: E402

img = Image.open(os.path.join(rh.REG, 'shots', 'th_sheet_s0.png')).convert('RGB')
px = img.load()
W, H = img.size

for num, box in [(1, (303, 753, 1056, 958)), (9, (303, 1798, 1056, 2003)), (3, (303, 983, 1056, 1188))]:
    x1, y1, x2, y2 = box
    print('--- 卡 %02d box=%s ---' % (num, box))
    for y in range(y2 - 90, y2):
        if y < 0 or y >= H:
            continue
        row = [px[x, y] for x in range(x1 + 5, min(x2 - 5, W))]
        # 统计「连续同色段」里长度 15..26 的段数（= 色块数）
        segs = []
        cur = 1
        for i in range(1, len(row)):
            if max(abs(row[i][k] - row[i - 1][k]) for k in range(3)) <= 10:
                cur += 1
            else:
                segs.append(cur)
                cur = 1
        segs.append(cur)
        boxes = [s for s in segs if 14 <= s <= 30]
        if len(boxes) >= 3:
            print('   y=%4d（卡内偏移 %3d） 15..30px 段数=%d 段长=%s' % (y, y - y1, len(boxes), boxes[:8]))
