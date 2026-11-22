# ruff: noqa
"""QV3：skeuomorphic 面板竖直剖面（v1.2.34 vs v1.2.31）与稿剖面对比。"""
import sys
from PIL import Image  # pyright: ignore[reportMissingImports]

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from p3cmp import p3_to_srgb  # noqa  # pyright: ignore[reportMissingImports]

S = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots'
SS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'


def hx(c):
    return '#%02X%02X%02X' % c


def profile(path, tag, x=400, y0=150, y1=400, step=12):
    im = p3_to_srgb(path).convert('RGB')
    print('== %s  x=%d ==' % (tag, x))
    px = im.load()
    prev = None
    for y in range(y0, y1, step):
        c = px[x, y]
        if c != prev:
            print('   y=%4d %s' % (y, hx(c)))
            prev = c


profile('%s\\qv1_skeuomorphic_engine.png' % S, 'v1.2.34')
profile('%s\\a13h_skeuomorphic_engine.png' % SS, 'v1.2.31（旧）')

# 稿剖面（sRGB 直读）
ren = Image.open(r'F:\workspace\pi-mobile\UI-Design-Gemini\renders\skeuomorphic_tablet_wide_engine.png').convert('RGB')
px = ren.load()
print('== 稿（1280x854 直读）x=400（≈面板中部）==')
prev = None
for y in range(15, 190, 6):
    c = px[400, y]
    if c != prev:
        print('   y=%4d %s' % (y, hx(c)))
        prev = c
