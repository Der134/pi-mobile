# -*- coding: utf-8 -*-
"""PY7（口径对照）：用 pipoc 的已知锚点（π logo，真机实测 #E8704E）在两种口径下读数：
  A) 稿 P3→sRGB 转换后  B) 稿按 sRGB 直读。谁更接近真机实测，谁就是正确口径。"""
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders\pipoc_tablet_wide_4pane.png'
DEV = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots\a13f_neubrutalism_4pane.png'  # 占位，稍后改用 pipoc 真机
REAL = (0xE8, 0x70, 0x4E)  # 真机 π logo 实测（`pa13`/`pxb` 时期记录的 #E8704E）


def h(c):
    return '#%02X%02X%02X' % c


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def med(im, x0, y0, x1, y1):
    cols = [im.getpixel((x, y)) for y in range(y0, y1) for x in range(x0, x1)]
    return tuple(int(sorted(c[i] for c in cols)[len(cols) // 2]) for i in range(3))


A = p3_to_srgb(REN).convert('RGB')
B = Image.open(REN).convert('RGB')
# π logo 区域（稿坐标）：x 20..50, y 16..44（前面 pr6 用过，命中 #E87048）
a = med(A, 20, 16, 50, 44)
b = med(B, 20, 16, 50, 44)
print('pipoc π logo（稿 x20..50,y16..44 中位数）：')
print('  A) P3→sRGB  = %s  Δ(对真机 %s) = %.1f' % (h(a), h(REAL), dist(a, REAL)))
print('  B) 直读sRGB = %s  Δ(对真机 %s) = %.1f' % (h(b), h(REAL), dist(b, REAL)))
# 再取一个中性锚点（白底）
an = med(A, 200, 300, 260, 340)
bn = med(B, 200, 300, 260, 340)
print('pipoc 会话栏卡底（中性锚点）：A=%s B=%s' % (h(an), h(bn)))
# 再取红/绿饱和锚点：模型键（#E87048 实底）与 OK 绿（若有）
print('模型键（稿 x380..560,y56..76）：A=%s B=%s（真机实测约 #E8704E）' % (
    h(med(A, 380, 56, 560, 76)), h(med(B, 380, 56, 560, 76))))
