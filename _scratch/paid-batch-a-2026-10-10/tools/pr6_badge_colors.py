# -*- coding: utf-8 -*-
"""PR6：从 04/15 稿量「徽标」专色（引擎栏状态徽标 / 模型键 / π logo）底与字。"""
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

R = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'


def h(c):
    return '#%02X%02X%02X' % c


def dominant(im, box):
    """区域内按量化计数取众数色（排除近黑/近白背景）。"""
    x0, y0, x1, y1 = box
    cnt = {}
    for y in range(y0, y1):
        for x in range(x0, x1):
            c = im.getpixel((x, y))
            k = (c[0] // 8 * 8, c[1] // 8 * 8, c[2] // 8 * 8)
            cnt[k] = cnt.get(k, 0) + 1
    return sorted(cnt.items(), key=lambda kv: -kv[1])[:4]


for tid in ('neubrutalism', 'organic', 'pipoc'):
    im = p3_to_srgb('%s\\%s_tablet_wide_4pane.png' % (R, tid)).convert('RGB')
    print('\n=== %s ===' % tid)
    print('  π logo 区(x 20..50, y 16..44) 众数:', [(h(c), n) for c, n in dominant(im, (20, 16, 50, 44))])
    print('  状态徽标区(x 1148..1200, y 22..40) 众数:', [(h(c), n) for c, n in dominant(im, (1148, 22, 1200, 40))])
    print('  模型键区(x 380..560, y 56..76) 众数:', [(h(c), n) for c, n in dominant(im, (380, 56, 560, 76))])
    print('  工具卡徽标(x 610..760, y 380..400) 众数:', [(h(c), n) for c, n in dominant(im, (610, 380, 760, 400))])
