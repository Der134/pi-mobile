# -*- coding: utf-8 -*-
"""10 hero：① 4pane 平坦区（1:1）② 引擎页 hero 卡**归一化**逐元素（稿 vs 机）。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from collections import Counter

from PIL import Image, ImageDraw, ImageFont

import pi
from p3cmp import p3_to_srgb

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-10-2026-10-09'
os.makedirs(OUT, exist_ok=True)
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'
S, OFF = 2.5, 31
lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 15)
D = os.path.join(pi.outdir(10), 'r2fix')
ren4 = pi.render('hero_tablet_wide_4pane.png')
renE = pi.render('hero_tablet_wide_engine.png')
dev4 = p3_to_srgb(os.path.join(D, 'wide_4pane.png'))
devE = p3_to_srgb(os.path.join(D, 'wide_engine.png'))
# 引擎页：真机内容列 → 归一化到 1280 宽（稿无 rail，见台账 S1）
COL, TOP = (251, 3140), 78
col = devE.crop((COL[0], TOP, COL[1], devE.size[1]))
K = col.width / 1280.0
normE = col.resize((1280, int(col.height / K)), Image.LANCZOS)
normE.save(os.path.join(OUT, 'devE_norm.png'))


def mode(img, box, scale=1.0, off=0):
    x1, y1, x2, y2 = box
    px = img.load()
    W, H = img.size
    c = Counter(px[int(x), int(y)] for x in range(int(x1 * scale), min(int(x2 * scale), W - 1), 2)
                for y in range(max(0, int((y1 + off) * scale)), min(int((y2 + off) * scale), H - 1), 2))
    return c.most_common(1)[0][0] if c else None


print('### ① 4pane（1:1）')
print('| 元素 | 稿 | 机 v1.1.67 | Δ |')
print('|---|---|---|---|')
for label, box in [
    ('页头底', (600, 50, 660, 70)),
    ('聊天栏底', (600, 500, 900, 540)),
    ('输入框底(空处)', (470, 758, 900, 770)),
    ('模型键', (395, 55, 430, 68)),
    ('会话栏 pane', (150, 600, 250, 650)),
    ('引擎栏 hero 卡', (1010, 40, 1180, 60)),
    ('引擎栏 hero 格1', (1015, 60, 1050, 72)),
    ('引擎栏 运行时卡', (1030, 120, 1200, 140)),
]:
    a, b = mode(ren4, box), mode(dev4, box, S, OFF)
    print('| %s | %s | %s | %s |' % (label, pi.hexs(a), pi.hexs(b), pi.dmax(a, b) if a and b else '—'))

print()
print('### ② 引擎页 hero 卡（归一化；normE 中 1 设计dp = %.3f px）' % (S / K))
print('| 元素 | 稿 | 机(归一化) | Δ |')
print('|---|---|---|---|')


def nmode(img, box):
    x1, y1, x2, y2 = box
    return mode(img, (x1, y1, x2, y2), S / K, 0)


for label, box in [
    ('hero 卡顶(渐变左)', (40, 20, 120, 30)),
    ('hero 卡底(渐变左)', (40, 85, 120, 95)),
    ('hero 格1 底', (60, 58, 200, 68)),
    ('hero 格2 底', (480, 58, 620, 68)),
    ('hero 格3 底', (890, 58, 1030, 68)),
    ('日志块底', (60, 540, 400, 560)),
    ('工作区路径框', (40, 720, 300, 735)),
    ('KPI 卡底', (60, 300, 200, 320)),
    ('canvas 底', (640, 420, 900, 460)),
]:
    a, b = mode(renE, box), nmode(normE, box)
    print('| %s | %s | %s | %s |' % (label, pi.hexs(a), pi.hexs(b), pi.dmax(a, b) if a and b else '—'))


def pair(name, rbox, zoom=1.5):
    x1, y1, x2, y2 = rbox
    rc = renE.crop(rbox)
    dc = normE.crop((int(x1 * S / K), int(y1 * S / K), int(x2 * S / K), int(y2 * S / K))).resize(rc.size, Image.LANCZOS)
    sz = (int(rc.width * zoom), int(rc.height * zoom))
    rc, dc = rc.resize(sz, Image.LANCZOS), dc.resize(sz, Image.LANCZOS)
    sh = Image.new('RGB', (sz[0] + 16, sz[1] * 2 + 48), (235, 235, 235))
    d = ImageDraw.Draw(sh)
    d.text((6, 4), name + '  上=稿 下=真机(归一化,P3→sRGB)', font=lab, fill=(0, 0, 0))
    sh.paste(rc, (8, 24))
    sh.paste(dc, (8, 24 + sz[1] + 8))
    p = os.path.join(OUT, name + '.png')
    sh.save(p)
    print('saved', p)


pair('H1_hero_card', (0, 8, 1280, 100), 1.0)
pair('H2_log_workdir', (0, 500, 700, 780), 1.0)
print('10 令牌: canvas %s / card %s / input %s / paneAlt %s / accent %s'
      % tuple(pi.hexs(pi.spec(10)[k]) for k in ('canvas', 'card', 'input', 'paneAlt', 'accent')))
