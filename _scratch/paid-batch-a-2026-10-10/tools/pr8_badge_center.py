import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from p3cmp import p3_to_srgb  # noqa

R = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'


def h(c):
    return '#%02X%02X%02X' % c


PTS = {'π logo 中心': (34, 30), '模型键中心': (470, 66), '状态徽标中心': (1240, 31), '工具卡徽标中心': (686, 390)}
for tid in ('neubrutalism', 'organic', 'pipoc', 'swiss'):
    im = p3_to_srgb(R + '\\' + tid + '_tablet_wide_4pane.png').convert('RGB')
    print('%-14s' % tid, ' | '.join('%s=%s' % (k, h(im.getpixel(v))) for k, v in PTS.items()))
