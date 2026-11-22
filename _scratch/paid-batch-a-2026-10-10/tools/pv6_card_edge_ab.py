import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image  # noqa

A = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots\a13_aurora_4pane.png'
B = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots\a13v2_aurora_4pane.png'
a = Image.open(A).convert('RGB')
b = Image.open(B).convert('RGB')


def h(c):
    return '#%02X%02X%02X' % c


print('会话卡上缘附近（x=500）:  v1.2.24 | v1.2.25')
for y in range(386, 418, 2):
    ca, cb = a.getpixel((500, y)), b.getpixel((500, y))
    mark = '  <<< 不同' if ca != cb else ''
    print('  y=%3d  %s | %s%s' % (y, h(ca), h(cb), mark))

print('\n主键（引擎栏绿键）上方（x=2600）:  v1.2.24 | v1.2.25')
for y in range(1590, 1630, 2):
    ca, cb = a.getpixel((2600, y)), b.getpixel((2600, y))
    mark = '  <<< 不同' if ca != cb else ''
    print('  y=%4d  %s | %s%s' % (y, h(ca), h(cb), mark))

print('\n引擎栏首卡上方（x=2600）:  v1.2.24 | v1.2.25')
for y in range(180, 215, 2):
    ca, cb = a.getpixel((2600, y)), b.getpixel((2600, y))
    mark = '  <<< 不同' if ca != cb else ''
    print('  y=%3d  %s | %s%s' % (y, h(ca), h(cb), mark))
