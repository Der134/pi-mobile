# ruff: noqa
"""QV2（v1.2.34 颜色更正量化复核）：真机 P3->sRGB 后与**稿直读**逐元素比 Δ。"""
import sys
from collections import Counter
from PIL import Image  # pyright: ignore[reportMissingImports]

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from p3cmp import p3_to_srgb  # noqa  # pyright: ignore[reportMissingImports]

S = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots'


def hx(c):
    return '#%02X%02X%02X' % c


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def mode_color(im, box, q=4, exclude_neutral=True):
    """区域内众数色（量化；可选排除近白/近黑/近灰）。"""
    x0, y0, x1, y1 = box
    cnt = Counter()
    for y in range(y0, y1, 2):
        for x in range(x0, x1, 2):
            c = im.getpixel((x, y))
            if exclude_neutral and (max(c) - min(c) < 18 or max(c) < 40 or min(c) > 235):
                continue
            cnt[(c[0] // q * q, c[1] // q * q, c[2] // q * q)] += 1
    return cnt.most_common(3)


def check(shot, name, box, target_hex, note=''):
    im = p3_to_srgb('%s\\%s' % (S, shot)).convert('RGB')
    top = mode_color(im, box)
    if not top:
        print('%-34s %-22s NO COLOR' % (shot, name))
        return
    got = top[0][0]
    tgt = tuple(int(target_hex[i:i + 2], 16) for i in (1, 3, 5))
    print('%-30s %-14s got %s  target %s  Δ=%.1f  %s' % (
        shot, name, hx(got), target_hex, dist(got, tgt), note))


print('== 1 bento hero（引擎页；稿 #1E56D0）==')
check('qv1_bento_engine.png', 'hero', (700, 130, 2600, 300), '#1E56D0')

print('== 4 neubrutalism 遥测三格（稿 #FFDE59/#5CE1E6/#FF66C4）==')
check('qv1_neubrutalism_engine.png', 'cell1 yellow', (350, 140, 1100, 300), '#FFDE59')
check('qv1_neubrutalism_engine.png', 'cell2 teal', (1300, 140, 2050, 300), '#5CE1E6')
check('qv1_neubrutalism_engine.png', 'cell3 magenta', (2250, 140, 3050, 300), '#FF66C4')

print('== 4/15 徽标（4pane；04 稿 #FFDE59 / 15 稿 #606C38）==')
check('qv1_neubrutalism_chat.png', 'pi logo', (64, 106, 147, 192), '#FFDE59')
check('qv1_neubrutalism_chat.png', 'model chip', (941, 232, 1395, 294), '#FFDE59')
check('qv1_organic_chat.png', 'pi logo', (64, 106, 147, 192), '#606C38')
check('qv1_organic_chat.png', 'model chip', (941, 232, 1395, 294), '#606C38')
check('qv1_organic_chat.png', 'engine badge', (2950, 100, 3170, 165), '#606C38')

print('== 21 pipoc 对照（4pane；稿 π logo (216,112,80)）==')
check('qv1_pipoc_chat.png', 'pi logo', (64, 106, 147, 192), '#D87050')

print('== 1 bento 对照（4pane π logo 稿 #1E56D0）==')
check('qv1_bento_chat.png', 'pi logo', (64, 106, 147, 192), '#1E56D0')

print('== 20 skeuomorphic VU 面板（点采样；稿直读 y=20 #784E2D / y=111 #3A2312 / y=176 #341F10）==')
for tag, f in [('v1.2.34', 'qv1_skeuomorphic_engine.png'), ('v1.2.31(旧)', 'a13h_skeuomorphic_engine.png')]:
    im = p3_to_srgb('%s\\%s' % (S, f)).convert('RGB')
    print('--', tag, im.size)
    for name, x, y, tgt in [('面板上带', 400, 175, '#5A3821'), ('面板中带', 400, 290, '#3A2312'),
                            ('面板下带', 400, 355, '#341F10')]:
        c = im.getpixel((x, y))
        print('   %-8s (%d,%d) %s  Δ(对稿 %.0f)' % (name, x, y, hx(c), dist(c, tuple(int(tgt[i:i + 2], 16) for i in (1, 3, 5)))))

print('== 18 aurora 主键 + 外晕 ==')
im = p3_to_srgb('%s\\qv1_aurora_engine.png' % S).convert('RGB')
for name, x, y, tgt in [('主键填充', 2552, 688, '#00F5A0'), ('下缘外 2px', 2552, 733, '#00F5A0'),
                        ('下缘外 8px', 2552, 739, '#00F5A0')]:
    c = im.getpixel((x, y))
    print('   %-10s (%d,%d) %s  Δ(对 #00F5A0 %.0f)' % (name, x, y, hx(c), dist(c, (0x00, 0xF5, 0xA0))))
