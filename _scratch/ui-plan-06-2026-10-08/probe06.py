# -*- coding: utf-8 -*-
"""06 flat 第二轮：稿 vs 真机 关键区取色 + 放大并排（引擎页顶部对齐版）。

稿 canvas = 1280×854，真机 DPR 2.5（1 稿像素 = 1dp）。
"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image, ImageDraw, ImageFont      # noqa: E402
import pi                                        # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-06-2026-10-08'
os.makedirs(OUT, exist_ok=True)
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'

ren = pi.render('flat_tablet_wide_engine.png')
dev = Image.open(r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\06-flat\r2\wide_engine_top.png').convert('RGB')

print('render', ren.size, 'device', dev.size)

PROBES = [
    # label,           稿(dp)         真机(px, 已含状态栏偏移 27dp)
    ('遥测块1 蓝',      (300, 30),    (300 * 5 // 2, (30 + 27) * 5 // 2)),
    ('遥测块2 绿',      (700, 30),    (700 * 5 // 2, (30 + 27) * 5 // 2)),
    ('遥测块3 红',      (1100, 30),   (1100 * 5 // 2, (30 + 27) * 5 // 2)),
    ('canvas 底',       (640, 130),   (640 * 5 // 2, (130 + 27) * 5 // 2)),
    ('运行卡 底',       (640, 215),   (640 * 5 // 2, (215 + 27) * 5 // 2)),
    ('日志块 底',       (600, 595),   (600 * 5 // 2, (595 + 27) * 5 // 2)),
    ('日志块 文字区',   (200, 575),   (200 * 5 // 2, (575 + 27) * 5 // 2)),
    ('工作区 输入底',   (600, 741),   (600 * 5 // 2, (741 + 27) * 5 // 2)),
]

print('\n| 探针 | 稿 | 真机 | Δ |')
print('|---|---|---|---|')
for label, rp, dp in PROBES:
    cr = pi.med(ren, rp[0], rp[1], 5)
    cd = pi.med(dev, dp[0], dp[1], 8)
    print('| %s | %s | %s | %d |' % (label, pi.hexs(cr), pi.hexs(cd), pi.dmax(cr, cd)))

# 放大并排：稿区 / 真机同区（×2.5 + 偏移）
def pair(name, rbox, zoom=1.6):
    x1, y1, x2, y2 = rbox
    rc = ren.crop(rbox)
    dc = dev.crop((int(x1 * 2.5), int((y1 + 27) * 2.5), int(x2 * 2.5), int((y2 + 27) * 2.5))).resize(rc.size, Image.LANCZOS)
    sz = (int(rc.width * zoom), int(rc.height * zoom))
    rc, dc = rc.resize(sz, Image.LANCZOS), dc.resize(sz, Image.LANCZOS)
    sheet = Image.new('RGB', (sz[0] + 16, sz[1] * 2 + 46), (235, 235, 235))
    d = ImageDraw.Draw(sheet)
    lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 16)
    d.text((6, 4), name + '  上=稿 下=真机', font=lab, fill=(0, 0, 0))
    sheet.paste(rc, (8, 24))
    sheet.paste(dc, (8, 24 + sz[1] + 8))
    p = os.path.join(OUT, name.replace(' ', '_') + '.png')
    sheet.save(p)
    print('saved', p)


pair('A_telemetry', (20, 10, 1270, 100), 1.2)
pair('B_runcard', (20, 155, 1270, 245), 1.4)
pair('C_kpi', (20, 255, 1270, 355), 1.2)
pair('D_logblock', (20, 520, 1270, 660), 1.2)
pair('E_hero', (20, 100, 800, 150), 1.6)
