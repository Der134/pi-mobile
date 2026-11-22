# -*- coding: utf-8 -*-
"""06 flat 第二轮：改前/改后 汇总拼图（4 组：日志块 / 引擎页按钮 / 右栏按钮栈 / 工具卡展开输出）。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image, ImageDraw, ImageFont      # noqa: E402
import pi                                        # noqa: E402

B = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\06-flat'
OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-06-2026-10-08'
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'
S = 2.5
lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 15)


def load(p):
    return Image.open(p).convert('RGB')


def dev_crop(img, rbox, off):
    x1, y1, x2, y2 = rbox
    return img.crop((int(x1 * S), int((y1 + off) * S), int(x2 * S), int((y2 + off) * S)))


def row(tiles, w=1180):
    """tiles = [(标题, 图)]，统一缩放到 w 宽后横排。"""
    out = []
    for name, im in tiles:
        k = w / float(im.width)
        out.append((name, im.resize((w, max(1, int(im.height * k))), Image.LANCZOS)))
    h = max(t.height for _, t in out) + 26
    c = Image.new('RGB', ((w + 12) * len(out) + 12, h + 8), (238, 238, 238))
    d = ImageDraw.Draw(c)
    x = 12
    for name, t in out:
        d.text((x, 4), name, font=lab, fill=(180, 0, 90))
        c.paste(t, (x, 24))
        x += w + 12
    return c


pre_e = load(os.path.join(B, r'r2\wide_engine_top.png'))        # v1.1.59 改前
pre_p = load(os.path.join(B, r'r2\wide_4pane.png'))
post_e = load(os.path.join(B, r'r2fix2\wide_engine_top.png'))    # v1.1.61 改后
post_p = load(os.path.join(B, r'r2fix2\wide_4pane.png'))
re_ = pi.render('flat_tablet_wide_engine.png')
r4 = pi.render('flat_tablet_wide_4pane.png')

parts = []
# ① 引擎日志块
parts.append(row([('稿 RENDER', re_.crop((20, 520, 900, 660))),
                  ('改前 v1.1.59（深板岩）', dev_crop(pre_e, (20, 520, 900, 660), 27)),
                  ('改后 v1.1.61（强调蓝+白字）', dev_crop(post_e, (20, 520, 900, 660), 27))]))
# ② 引擎页运行卡按钮
parts.append(row([('稿 RENDER（三键全中性）', re_.crop((930, 170, 1275, 235))),
                  ('改前 v1.1.59（强制重启误红）', dev_crop(pre_e, (930, 170, 1275, 235), 27)),
                  ('改后 v1.1.61（中性）', dev_crop(post_e, (930, 170, 1275, 235), 27))], w=600))
# ③ 右栏按钮栈
parts.append(row([('稿 RENDER（停止引擎=红）', r4.crop((950, 645, 1275, 850))),
                  ('改前 v1.1.59（无红）', dev_crop(pre_p, (950, 645, 1275, 850), 31)),
                  ('改后 v1.1.61（红字红边）', dev_crop(post_p, (950, 645, 1275, 850), 31))], w=420))
# ④ 工具卡展开输出（改前 = v1.1.60 蓝底深字不可读；改后 = v1.1.61 蓝底白字）
exp_pre = load(os.path.join(B, r'r2fix\tc_08_expanded.png')).crop((900, 560, 2450, 960))
exp_post = load(os.path.join(B, r'r2fix2\v61_03_expanded.png')).crop((900, 560, 2450, 960))
parts.append(row([('改前 v1.1.60（F-20 未修：深字压蓝底）', exp_pre),
                  ('改后 v1.1.61（蓝底白字，可读）', exp_post)], w=1180))

W = max(p.width for p in parts) + 20
H = sum(p.height + 14 for p in parts) + 10
sheet = Image.new('RGB', (W, H), (250, 250, 250))
d = ImageDraw.Draw(sheet)
y = 6
for p in parts:
    sheet.paste(p, (10, y))
    y += p.height + 14
p = os.path.join(OUT, 'FINAL-06-before-after.png')
sheet.save(p)
print('saved', p, sheet.size)
