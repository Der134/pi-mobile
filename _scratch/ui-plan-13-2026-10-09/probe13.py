# -*- coding: utf-8 -*-
"""13 executive：① 4pane 平坦区（1:1）② 引擎页章节块/指标行/日志/工作区（归一化）③ 交付对图。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from collections import Counter

from PIL import Image, ImageDraw, ImageFont

import pi
from p3cmp import p3_to_srgb

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-13-2026-10-09'
os.makedirs(OUT, exist_ok=True)
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'
S, OFF = 2.5, 31
lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 15)
D = os.path.join(pi.outdir(13), 'r2fix')
ren4 = pi.render('executive_tablet_wide_4pane.png')
renE = pi.render('executive_tablet_wide_engine.png')
dev4 = p3_to_srgb(os.path.join(D, 'wide_4pane.png'))
devE = p3_to_srgb(os.path.join(D, 'wide_engine.png'))
COL, TOP = (251, 3140), 78
col = devE.crop((COL[0], TOP, COL[1], devE.size[1]))
K = 1280.0 / col.width
normE = col.resize((1280, int(col.height * K)), Image.LANCZOS)
normE.save(os.path.join(OUT, 'devE_norm.png'))
KP = S * K


def mode(img, box, scale=1.0, off=0):
    x1, y1, x2, y2 = box
    px = img.load()
    W, H = img.size
    c = Counter(px[int(x), int(y)] for x in range(int(x1 * scale), min(int(x2 * scale), W - 1), 1)
                for y in range(max(0, int((y1 + off) * scale)), min(int((y2 + off) * scale), H - 1), 1))
    return c.most_common(1)[0][0] if c else None


def sat(img, box, scale=1.0, off=0):
    """最饱和像素（找彩色小元素：点/图标）。"""
    x1, y1, x2, y2 = box
    px = img.load()
    best, bs = None, -1
    for x in range(int(x1 * scale), int(x2 * scale)):
        for y in range(max(0, int((y1 + off) * scale)), int((y2 + off) * scale)):
            c = px[x, y][:3]
            s = max(c) - min(c)
            if s > bs:
                bs, best = s, c
    return best


print('### ① 4pane（1:1）')
print('| 元素 | 稿 | 机 v1.1.69 | Δ |')
print('|---|---|---|---|')
for label, box in [
    ('页头底', (700, 50, 760, 70)),
    ('聊天栏底', (600, 500, 900, 540)),
    ('输入 pill(空处)', (470, 758, 900, 770)),
    ('模型键底', (400, 55, 430, 66)),
    ('模型键文字最饱和', (395, 52, 440, 70)),
    ('会话栏 pane', (150, 600, 250, 650)),
    ('引擎栏 运行时卡', (1030, 120, 1200, 140)),
]:
    a, b = mode(ren4, box), mode(dev4, box, S, OFF)
    print('| %s | %s | %s | %s |' % (label, pi.hexs(a), pi.hexs(b), pi.dmax(a, b) if a and b else '—'))
print('| 模型键最饱和像素 | %s | %s | |' % (pi.hexs(sat(ren4, (380, 50, 460, 72))), pi.hexs(sat(dev4, (380, 50, 460, 72), S, OFF))))

print()
print('### ② 引擎页（归一化 %.3f px/设计dp）' % KP)
print('| 元素 | 稿 | 机(归一化) | Δ |')
print('|---|---|---|---|')
for label, box in [
    ('章节条左竖线', (24, 30, 28, 40)),
    ('CHAPTER 文字', (40, 32, 140, 42)),
    ('章节块底', (600, 30, 900, 45)),
    ('指标1 值', (48, 55, 110, 65)),
    ('指标2 值(中)', (455, 55, 500, 65)),
    ('指标3 值', (860, 55, 915, 65)),
    ('指标行底(空处)', (600, 70, 800, 80)),
    ('日志块内', (700, 545, 900, 555)),
    ('工作区框(卡内)', (200, 700, 500, 712)),
    ('KPI 卡底', (200, 330, 400, 340)),
]:
    a = mode(renE, box)
    b = mode(normE, (int(box[0] * KP), int(box[1] * KP), int(box[2] * KP), int(box[3] * KP)))
    print('| %s | %s | %s | %s |' % (label, pi.hexs(a), pi.hexs(b), pi.dmax(a, b) if a and b else '—'))
print('| 指标1/2/3 最饱和像素 | %s / %s / %s | %s / %s / %s | |' % (
    pi.hexs(sat(renE, (20, 45, 220, 75))), pi.hexs(sat(renE, (420, 45, 620, 75))), pi.hexs(sat(renE, (820, 45, 1020, 75))),
    pi.hexs(sat(normE, (int(20 * KP), int(45 * KP), int(220 * KP), int(75 * KP)))),
    pi.hexs(sat(normE, (int(420 * KP), int(45 * KP), int(620 * KP), int(75 * KP)))),
    pi.hexs(sat(normE, (int(820 * KP), int(45 * KP), int(1020 * KP), int(75 * KP))))))


def pair(name, rbox, zoom=1.3):
    x1, y1, x2, y2 = rbox
    rc = renE.crop(rbox)
    dc = normE.crop((int(x1 * KP), int(y1 * KP), int(x2 * KP), int(y2 * KP))).resize(rc.size, Image.LANCZOS)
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


pair('E1_telemetry', (0, 10, 1280, 110), 1.0)
pair('E2_log_workdir', (0, 480, 900, 780), 1.0)
print('13 令牌: canvas %s card %s pane %s paneAlt %s soft %s accent %s accentStrong %s input %s'
      % tuple(pi.hexs(pi.spec(13)[k]) for k in ('canvas', 'card', 'pane', 'paneAlt', 'soft', 'accent', 'accentStrong', 'input')))

