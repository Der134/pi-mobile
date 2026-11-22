# -*- coding: utf-8 -*-
"""PR3：真机 aurora 与稿在**同一纵向扫描线**上的边缘光对比（2.5× 映射）。"""
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

dev = Image.open(r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots\a13_aurora_4pane.png').convert('RGB')
ren = p3_to_srgb(r'F:\workspace\pi-mobile\UI-Design-Gemini\renders\aurora_tablet_wide_4pane.png').convert('RGB')
print('dev', dev.size, 'ren', ren.size)


def h(c):
    return '#%02X%02X%02X' % c


print('\n会话卡 1 上缘（稿 x=200 → 真机 x=500）')
for y in range(100, 130, 2):
    print('   ren y=%3d %s   |  dev y=%4d %s' % (y, h(ren.getpixel((200, y))),
                                                int(y * 2.5), h(dev.getpixel((500, int(y * 2.5))))))

print('\n引擎栏首卡上缘（稿 x=1120 → 真机 x=2800）')
for y in range(55, 80, 2):
    print('   ren y=%3d %s   |  dev y=%4d %s' % (y, h(ren.getpixel((1120, y))),
                                                int(y * 2.5), h(dev.getpixel((2800, int(y * 2.5))))))

print('\n主键（连通性自检）上缘（稿 x=1120 → 真机 x=2800）')
for y in range(658, 676, 2):
    print('   ren y=%3d %s   |  dev y=%4d %s' % (y, h(ren.getpixel((1120, y))),
                                                int(y * 2.5), h(dev.getpixel((2800, int(y * 2.5))))))
