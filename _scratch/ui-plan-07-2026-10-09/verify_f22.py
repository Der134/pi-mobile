# -*- coding: utf-8 -*-
"""F-22 复验 + 交付图：自检卡（稿 / 改前 v1.1.63 蓝块 / 改后 v1.1.64 纯文本）。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image, ImageDraw, ImageFont      # noqa: E402
import pi                                        # noqa: E402
from p3cmp import p3_to_srgb                     # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-07-2026-10-09'
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'
S, OFF = 2.5, 46          # 竖屏状态栏偏移
lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 16)

ren = pi.render('dimensional_tablet_portrait.png')
pre = p3_to_srgb(os.path.join(pi.outdir(7), 'r2fix', 'portrait_top.png'))
post = p3_to_srgb(os.path.join(pi.outdir(7), 'r2fix2', 'portrait_top.png'))

# 真机竖屏：内容列 x = 251..2075px（730dp）；稿 0..854dp ⇒ 归一化到 854 宽
def devcrop(img, y0, y1):
    return img.crop((251, int((y0 + OFF) * S), 251 + int(854 * 730 / 854 * S), int((y1 + OFF) * S))) \
        if False else img.crop((251, int((y0 + OFF) * S), 2075, int((y1 + OFF) * S)))


tiles = [
    ('稿 RENDER（纯文本）', ren.crop((0, 845, 854, 910))),
    ('改前 v1.1.63（codeBg 蓝块）', devcrop(pre, 845, 910)),
    ('改后 v1.1.64（纯文本）', devcrop(post, 845, 910)),
]
Z = 1.5
rows = []
for name, im in tiles:
    w = 854
    im = im.resize((w, max(1, int(im.height * w / im.width))), Image.LANCZOS)
    rows.append((name, im.resize((int(w * Z), int(im.height * Z)), Image.LANCZOS)))
W = max(r[1].width for r in rows) + 24
H = sum(r[1].height + 36 for r in rows) + 14
sh = Image.new('RGB', (W, H), (242, 242, 242))
d = ImageDraw.Draw(sh)
y = 8
for name, im in rows:
    d.text((12, y), name, font=lab, fill=(185, 0, 90))
    sh.paste(im, (12, y + 22))
    y += im.height + 36
p = os.path.join(OUT, 'F22_selftest_before_after.png')
sh.save(p)
print('saved', p, sh.size)

# 定量：自检提示行背景色（真机内容列中部）
for tag, img in (('改前 v1.1.63', pre), ('改后 v1.1.64', post)):
    px = img.load()
    # 在内容列里找提示行：y 范围 (845+46)*2.5 .. (900+46)*2.5，x 400..1200
    best = None
    for y in range(int((845 + OFF) * S), int((905 + OFF) * S)):
        cnt = sum(1 for x in range(300, 1900, 5) if sum(px[x, y][:3]) < 700)
        if cnt > 40:
            best = y
            break
    if best is None:
        print(tag, '未找到提示行')
        continue
    row = [px[x, best][:3] for x in range(300, 1900, 5)]
    from collections import Counter
    c = Counter(row).most_common(1)[0]
    print('%s：提示行 y=%d 主要底色=%s（占比 %.0f%%）' % (tag, best, pi.hexs(c[0]), 100.0 * c[1] / len(row)))
