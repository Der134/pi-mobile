# 决定性取样：真机截图里多个「应是 accent」的表面中心色 vs 令牌/渲染图
import statistics
from PIL import Image

D = Image.open(r'F:\workspace\pi-mobile\_scratch\pixel-2026-10-08\07_row2.png').convert('RGB')
R = Image.open(r'F:\workspace\pi-mobile\UI-Design-Gemini\renders\pipoc_tablet_wide_4pane.png').convert('RGB')
S = 2.5


def med(img, cx, cy, r=5):
    px = img.load()
    v = [px[int(cx + dx), int(cy + dy)]
         for dx in range(-r, r + 1) for dy in range(-r, r + 1)]
    return tuple(int(statistics.median(c[i] for c in v)) for i in range(3))


def hx(c):
    return '#%02X%02X%02X' % c


# 渲染坐标（render）→ 真机坐标 ×2.5
PTS = [
    # 大块 accent 表面（避开文字）
    ('model_chip_left_inner', 372, 61),
    ('model_chip_right_inner', 462, 61),
    ('new_btn_inner', 300, 31),
    ('send_circle_inner', 927, 795),
    ('team_badge_inner', 861, 27),
    ('primary_btn_inner', 1050, 682),
    # 已知非 accent 的底色（对照：应精确等于令牌）
    ('page_bg', 600, 500),
    ('card_white', 700, 575),
    ('rail_bg', 20, 400),
]
print('%-24s %-9s %-9s %s' % ('element', 'render', 'device', 'maxD'))
for n, x, y in PTS:
    a = med(R, x, y)
    b = med(D, x * S, y * S)
    d = max(abs(a[i] - b[i]) for i in range(3))
    print('%-24s %-9s %-9s %3d' % (n, hx(a), hx(b), d))
