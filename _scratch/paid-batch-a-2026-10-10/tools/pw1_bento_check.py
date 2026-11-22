# ruff: noqa
"""PW1（v1.2.36 真机复核 #1）：bento 日志/思考块 = 稿 hero 蓝 `#1E56D0`（用户 2026-10-10 拍板）。

判据：切到 01 bento → 引擎页截屏 → 日志卡区域（v1.2.35 实测 x 284..3104 / y 1790..2094）
众数色（真机 P3→sRGB）对稿 `#1E56D0` Δ≤10；v1.2.35 同区域为 `#1E2220`（旧规格值）。
纪律：每次点击前重新 dump；结束还原 21 pipoc + 引擎页 + 自动旋转。
"""
import io
import sys
import time

import tp
import pi

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from p3cmp import p3_to_srgb  # noqa
from PIL import Image  # noqa
from collections import Counter  # noqa

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pw1_bento.txt'
LAND = (3200, 2136)
L = []


def log(m):
    L.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def nav_tap(label, tries=3):
    for _ in range(tries):
        xml = tp.dump('pw1_nav')
        for n in pi.nodes(xml):
            blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
            if n.get('clickable') == 'true' and label in blob:
                pi.tap(n['cx'], n['cy'], 1.4)
                return True
        time.sleep(0.6)
    return False


def open_picker():
    if not nav_tap('设置', 3):
        return 'no-settings'
    time.sleep(0.8)
    if not nav_tap('外观', 3):
        return 'no-appearance'
    time.sleep(0.9)
    if not nav_tap('选择主题', 3):
        return 'no-pick-theme'
    return 'ok'


def pick(num):
    want = '%02d ' % num
    for i in range(6):
        for n in pi.nodes(tp.dump('pw1_p%d' % i)):
            b = ((n.get('content-desc') or '') + (n.get('text') or '')).replace('&#10;', ' ').replace('\n', ' ')
            if n.get('clickable') == 'true' and b.startswith(want):
                pi.tap(n['cx'], n['cy'], 2.0)
                return b[:30]
        pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.7)
    return None


def close_picker():
    xml = tp.dump('pw1_close')
    for n in pi.nodes(xml):
        blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
        if n.get('clickable') == 'true' and '关闭' in blob:
            pi.tap(n['cx'], n['cy'], 1.4)
            return True
    return False


def hx(c):
    return '#%02X%02X%02X' % c


def mode_color(path, box, q=4):
    im = p3_to_srgb(path).convert('RGB')
    x0, y0, x1, y1 = box
    cnt = Counter()
    for y in range(y0, y1, 3):
        for x in range(x0, x1, 3):
            cnt[(im.getpixel((x, y))[0] // q * q, im.getpixel((x, y))[1] // q * q, im.getpixel((x, y))[2] // q * q)] += 1
    c = cnt.most_common(1)[0][0] if cnt else None
    return c


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


log('=== PW1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != LAND:
    pi.rotate('landscape')
    time.sleep(1.5)
log('focus=%s size=%s' % (pi.focused(), pi.shot_size()))

# 切 01 bento（非官方主题 ⇒ 只需点卡片）
st = open_picker()
if st != 'ok':
    log('!! open_picker=%s' % st)
    raise SystemExit(1)
got = pick(1)
log('卡片=%r' % got)
time.sleep(1.3)
close_picker()
time.sleep(0.8)

# 引擎页截图
nav_ok = nav_tap('引擎', 3)
time.sleep(2.0)
img, path = tp.shot('pw1_bento_engine')
log('引擎页=%s 尺寸=%s 非白=%.4f' % (nav_ok, img.size, pi.nonwhite(img)))

# 采样日志卡区域（与 v1.2.35 同一区域）
c = mode_color(path, (400, 1800, 2800, 2080))
log('日志卡区域众数 = %s' % hx(c))
tgt = (0x1E, 0x56, 0xD0)
log('对稿 #1E56D0 Δ=%.1f（判据 ≤10）' % dist(c, tgt))
# 反向对照：旧规格值不应再出现
log('是否仍近 #1E2220：%s' % (dist(c, (0x1E, 0x22, 0x20)) <= 10))

# 收尾：回 21 pipoc + 引擎页 + 旋转还原
if open_picker() == 'ok':
    pick(21)
    time.sleep(1.0)
    close_picker()
nav_tap('引擎', 2)
pi.restore_rotation()
log('收尾：21 pipoc；accel=%s' % pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip())

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
