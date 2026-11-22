# -*- coding: utf-8 -*-
"""标定⑥：量 dump 坐标与截图像素的**系统性偏移**（用模型选择器底栏的边界做主判据）。

做法：st02_model_picker.png 里底栏是浅色卡、上方是暗色 scrim；
      逐行统计「整行亮度均值」突变处 = 底栏上边界，与 dump（Scrim 底边 1400）比较。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rh  # noqa: E402
from PIL import Image  # noqa: E402

S = os.path.join(rh.REG, 'shots')


def rowmean(img, y):
    px = img.load()
    W = img.size[0]
    n = 0
    tot = 0
    for x in range(200, W - 200, 40):
        c = px[x, y]
        tot += (c[0] + c[1] + c[2]) / 3.0
        n += 1
    return tot / n


def scan(tag, lo, hi):
    img = Image.open(os.path.join(S, tag)).convert('RGB')
    print('=== %s %s ===' % (tag, img.size))
    prev = None
    for y in range(lo, hi):
        m = rowmean(img, y)
        if prev is not None and abs(m - prev) > 25:
            print('  y=%4d 行均值 %6.1f → %6.1f（突变 %6.1f）' % (y, prev, m, m - prev))
        prev = m


if __name__ == '__main__':
    scan('st02_model_picker.png', 1200, 1500)   # dump 期望：Scrim 底 = 1400（底栏上边界）
    scan('st02_model_picker.png', 2900, 3200)   # 屏底
