# -*- coding: utf-8 -*-
"""标定⑤：直接打印卡 01 色块行的原图像素（排查采样口径）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rh  # noqa: E402
from PIL import Image  # noqa: E402

img = Image.open(os.path.join(rh.REG, 'shots', 'th_sheet_s0.png')).convert('RGB')
px = img.load()
for y in (875, 878, 880):
    vals = ['%d:#%02X%02X%02X' % (x, px[x, y][0], px[x, y][1], px[x, y][2])
            for x in range(360, 540, 20)]
    print('y=%d %s' % (y, ' '.join(vals)))
print('med(378,878)=', rh.med(img, 378, 878, 5), ' px=', px[378, 878])
print('med(353,878)=', rh.med(img, 353, 878, 5), ' px=', px[353, 878])
print('med(313,878)=', rh.med(img, 313, 878, 5), ' px=', px[313, 878])
print('med(393,878)=', rh.med(img, 393, 878, 5), ' px=', px[393, 878])
