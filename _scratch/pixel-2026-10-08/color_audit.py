# 逐点取色对账：官方渲染图 vs 真机截图（渲染图 1280x854，真机 3200x2136 = 2.5x）
import statistics
from PIL import Image

RENDER = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders\pipoc_tablet_wide_4pane.png'
DEVICE = r'F:\workspace\pi-mobile\_scratch\pixel-2026-10-08\05_chat_fixed.png'
SCALE = 2.5

PTS = [
    ('rail_bg',             20, 400),
    ('rail_active_tile',    28, 211),
    ('rail_icon_idle',      28, 113),
    ('sessions_new_btn',   310,  31),
    ('session_active_card',250, 168),
    ('session_idle_card',  250, 250),
    ('chat_hdr_bg',        600,  40),
    ('team_pill_bg',       800,  27),
    ('team_badge',         861,  27),
    ('model_chip_bg',      480,  60),
    ('thinking_chip_bg',   610,  60),
    ('metric_pill_bg',     815,  60),
    ('user_bubble_bg',     700, 240),
    ('thinking_block_bg',  700, 345),
    ('tool_card_bg',       700, 420),
    ('tool_args_strip',    700, 467),
    ('assistant_block_bg', 700, 575),
    ('composer_input_bg',  650, 795),
    ('composer_send_btn',  927, 795),
    ('pane_card_bg',      1100, 120),
    ('pane_mcp_chip',     1185, 271),
    ('pane_primary_btn',  1100, 682),
    ('pane_stop_btn',     1100, 816),
]


def patch(img, cx, cy, r=4):
    px = img.convert('RGB').load()
    vals = []
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            x, y = int(cx + dx), int(cy + dy)
            if 0 <= x < img.width and 0 <= y < img.height:
                vals.append(px[x, y])
    r_ = statistics.median(v[0] for v in vals)
    g_ = statistics.median(v[1] for v in vals)
    b_ = statistics.median(v[2] for v in vals)
    return (int(r_), int(g_), int(b_))


def hx(c):
    return '#%02X%02X%02X' % c


def delta(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2]))


ren = Image.open(RENDER)
dev = Image.open(DEVICE)
print('%-20s %-9s %-9s %s' % ('element', 'render', 'device', 'maxΔ'))
print('-' * 56)
rows = []
for name, x, y in PTS:
    cr = patch(ren, x, y)
    cd = patch(dev, x * SCALE, y * SCALE)
    d = delta(cr, cd)
    flag = '  <== 差异' if d >= 12 else ''
    rows.append((name, cr, cd, d))
    print('%-20s %-9s %-9s %3d%s' % (name, hx(cr), hx(cd), d, flag))
