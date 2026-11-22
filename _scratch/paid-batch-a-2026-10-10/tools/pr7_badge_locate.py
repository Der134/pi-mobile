import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from p3cmp import p3_to_srgb  # noqa

R = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'


def h(c):
    return '#%02X%02X%02X' % c


for tid in ('neubrutalism', 'organic', 'pipoc'):
    im = p3_to_srgb(R + '\\' + tid + '_tablet_wide_4pane.png').convert('RGB')
    print('=== %s 引擎栏页头横切 y=31（x 1080..1275）===' % tid)
    print('  ' + ' '.join('%d:%s' % (x, h(im.getpixel((x, 31)))) for x in range(1080, 1276, 12)))
    print('  竖切 x=1160（y 14..46）')
    print('  ' + ' '.join('%d:%s' % (y, h(im.getpixel((1160, y)))) for y in range(14, 47, 3)))
