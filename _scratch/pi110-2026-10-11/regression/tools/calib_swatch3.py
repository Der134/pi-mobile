# -*- coding: utf-8 -*-
"""标定③：在**实际截图**里扫出主题卡色块行的真实位置与颜色（不接设备）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rh  # noqa: E402
from PIL import Image  # noqa: E402


def scan(tag, box, y_lo=0, y_hi=250):
    img = Image.open(os.path.join(rh.REG, 'shots', tag)).convert('RGB')
    px = img.load()
    W, H = img.size
    x1, y1, x2, y2 = box
    y2c = min(y2, H - 1)
    print('=== %s 卡 box=%s（图 %s）===' % (tag, box, (W, H)))
    for y in range(y1 + y_lo, min(y1 + y_hi, y2c)):
        row = [px[x, y] for x in range(x1 + 5, min(x2 - 5, W))]
        # 找连续同色段（>12px 且非白非卡底）
        segs = []
        cur = [row[0]]
        for c in row[1:]:
            if max(abs(c[k] - cur[-1][k]) for k in range(3)) <= 10:
                cur.append(c)
            else:
                segs.append(cur)
                cur = [c]
        segs.append(cur)
        colored = [s for s in segs if len(s) >= 14]
        if len(colored) >= 2:
            # 每段取中位色
            meds = []
            for s in colored[:6]:
                m = tuple(sorted(c[k] for c in s)[len(s) // 2] for k in range(3))
                meds.append(('#%02X%02X%02X' % m, len(s)))
            print('  y=%4d 偏移%3d 彩色段=%s' % (y, y - y1, meds))


if __name__ == '__main__':
    # 卡 21/22 在第二张截图里（sheet 已滚动）
    scan('th_sheet_s0.png', (303, 753, 1056, 958))          # 卡 01
    scan('th_sheet_s1.png', (303, 2890, 1056, 3100))        # 卡 21
    scan('th_sheet_s1.png', (1081, 2890, 1833, 3095))       # 卡 22
