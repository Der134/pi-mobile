# -*- coding: utf-8 -*-
"""09 oled：空/实底栅格取色（稿 vs 真机 P3→sRGB）+ 关键区并排。

要点：只取**大片平坦区**，避开文字/图标；4pane 两侧都含 rail ⇒ 1:1 可比。
"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image, ImageDraw, ImageFont      # noqa: E402
import pi                                        # noqa: E402
from p3cmp import p3_to_srgb                     # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-09-2026-10-09'
os.makedirs(OUT, exist_ok=True)
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'
S, OFF = 2.5, 31
lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 15)
D = os.path.join(pi.outdir(9), 'r2fix')

ren4 = pi.render('oled_tablet_wide_4pane.png')
renE = pi.render('oled_tablet_wide_engine.png')
dev4 = p3_to_srgb(os.path.join(D, 'wide_4pane.png'))
devE = p3_to_srgb(os.path.join(D, 'wide_engine.png'))


def mode(img, box, scale=1.0, off=0):
    x1, y1, x2, y2 = box
    from collections import Counter
    px = img.load()
    W, H = img.size
    c = Counter(px[int(x), int(y)]
                for x in range(int(x1 * scale), min(int(x2 * scale), W - 1), 2)
                for y in range(min(int((y1 + off) * scale), H - 2), min(int((y2 + off) * scale), H - 1), 2))
    return c.most_common(1)[0][0] if c else None


print('| 元素（4pane, 1:1） | 稿 | 真机(P3→sRGB) | Δ | 规格令牌 |')
print('|---|---|---|---|---|')
probes = [
    ('rail 底', (20, 400, 60, 460)),
    ('会话栏 pane', (150, 600, 250, 650)),
    ('会话卡 card（非选中）', (150, 830, 330, 880)),
    ('引擎栏 运行时卡', (1030, 120, 1200, 140)),
    ('引擎栏 已加载卡', (1030, 300, 1200, 320)),
    ('引擎栏 telemetry 块', (1000, 450, 1060, 470)),
]
for label, box in probes:
    cr = mode(ren4, box)
    cd = mode(dev4, box, S, OFF)
    print('| %s | %s | %s | %s | |' % (label, pi.hexs(cr), pi.hexs(cd), '—' if (cr is None or cd is None) else pi.dmax(cr, cd)))

print()
print('引擎页稿（无 rail）关键区：')
for label, box in [('canvas', (640, 120, 900, 140)), ('引擎运行中卡', (300, 200, 600, 215)),
                   ('日志块内', (300, 520, 900, 560)), ('日志卡面(块下方)', (300, 575, 900, 585)),
                   ('工作区路径框', (100, 715, 600, 735)), ('KPI 卡', (100, 270, 300, 290))]:
    print('   稿 %-18s %s' % (label, pi.hexs(mode(renE, box))))

spec = pi.spec(9)
print()
print('09 令牌: canvas %s / pane %s / paneAlt %s / card %s / input %s / soft %s / codeBg %s'
      % tuple(pi.hexs(spec[k]) for k in ('canvas', 'pane', 'paneAlt', 'card', 'input', 'soft', 'codeBg')))


def pair(name, ren, dev, rbox, zoom=1.4, off=OFF):
    x1, y1, x2, y2 = rbox
    rc = ren.crop(rbox)
    dc = dev.crop((int(x1 * S), int((y1 + off) * S), int(x2 * S), int((y2 + off) * S))).resize(rc.size, Image.LANCZOS)
    sz = (int(rc.width * zoom), int(rc.height * zoom))
    rc, dc = rc.resize(sz, Image.LANCZOS), dc.resize(sz, Image.LANCZOS)
    sh = Image.new('RGB', (sz[0] + 16, sz[1] * 2 + 48), (235, 235, 235))
    d = ImageDraw.Draw(sh)
    d.text((6, 4), name + '  上=稿 下=真机(P3→sRGB)', font=lab, fill=(200, 200, 200))
    sh.paste(rc, (8, 24))
    sh.paste(dc, (8, 24 + sz[1] + 8))
    p = os.path.join(OUT, name + '.png')
    sh.save(p)
    print('saved', p)


pair('A_engine_col', ren4, dev4, (960, 30, 1280, 700), 1.1)
pair('B_header', ren4, dev4, (350, 15, 990, 80), 1.6)
pair('C_session_list', ren4, dev4, (76, 10, 345, 320), 1.3)
