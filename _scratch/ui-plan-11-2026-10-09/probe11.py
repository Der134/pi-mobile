# -*- coding: utf-8 -*-
"""11 feature：① 4pane 平坦区（1:1）② 引擎页遥测条/日志块（归一化）③ 交付对图。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from collections import Counter

from PIL import Image, ImageDraw, ImageFont

import pi
from p3cmp import p3_to_srgb

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-11-2026-10-09'
os.makedirs(OUT, exist_ok=True)
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'
S, OFF = 2.5, 31
lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 15)
D = os.path.join(pi.outdir(11), 'r2fix')
ren4 = pi.render('feature_tablet_wide_4pane.png')
renE = pi.render('feature_tablet_wide_engine.png')
dev4 = p3_to_srgb(os.path.join(D, 'wide_4pane.png'))
devE = p3_to_srgb(os.path.join(D, 'wide_engine.png'))
COL, TOP = (251, 3140), 78
col = devE.crop((COL[0], TOP, COL[1], devE.size[1]))
K = 1280.0 / col.width
normE = col.resize((1280, int(col.height * K)), Image.LANCZOS)
normE.save(os.path.join(OUT, 'devE_norm.png'))
KP = S * K          # normE px / 设计 dp


def mode(img, box, scale=1.0, off=0):
    x1, y1, x2, y2 = box
    px = img.load()
    W, H = img.size
    c = Counter(px[int(x), int(y)] for x in range(int(x1 * scale), min(int(x2 * scale), W - 1), 2)
                for y in range(max(0, int((y1 + off) * scale)), min(int((y2 + off) * scale), H - 1), 2))
    return c.most_common(1)[0][0] if c else None


print('### ① 4pane（1:1）')
print('| 元素 | 稿 | 机 v1.1.68 | Δ |')
print('|---|---|---|---|')
for label, box in [
    ('页头底', (700, 50, 760, 70)),
    ('聊天栏底', (600, 500, 900, 540)),
    ('输入 pill(空处)', (470, 758, 900, 770)),
    ('模型键', (395, 55, 430, 68)),
    ('会话栏 pane', (150, 600, 250, 650)),
    ('引擎栏 遥测格1', (1010, 60, 1050, 74)),
    ('引擎栏 遥测格2', (1105, 60, 1145, 74)),
    ('引擎栏 遥测格3', (1200, 60, 1240, 74)),
    ('引擎栏 遥测容器', (1005, 40, 1240, 50)),
    ('引擎栏 运行时卡', (1030, 120, 1200, 140)),
]:
    a, b = mode(ren4, box), mode(dev4, box, S, OFF)
    print('| %s | %s | %s | %s |' % (label, pi.hexs(a), pi.hexs(b), pi.dmax(a, b) if a and b else '—'))

print()
print('### ② 引擎页（归一化 %.3f px/设计dp）' % KP)
print('| 元素 | 稿 | 机(归一化) | Δ |')
print('|---|---|---|---|')
for label, box in [
    ('遥测容器底', (700, 30, 900, 40)),
    ('遥测格1 内', (60, 60, 200, 70)),
    ('遥测格2 内', (480, 60, 620, 70)),
    ('遥测格3 内', (890, 60, 1030, 70)),
    ('遥测格边框1', (40, 52, 430, 56)),
    ('日志块内(空处)', (700, 545, 900, 555)),
    ('KPI 卡底', (200, 330, 400, 340)),
    ('canvas', (700, 420, 900, 450)),
]:
    a = mode(renE, box)
    b = mode(normE, (int(box[0] * KP), int(box[1] * KP), int(box[2] * KP), int(box[3] * KP)))
    print('| %s | %s | %s | %s |' % (label, pi.hexs(a), pi.hexs(b), pi.dmax(a, b) if a and b else '—'))


def pair(name, rbox, zoom=1.4):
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


pair('T1_telemetry', (0, 8, 1280, 110), 1.0)
pair('T2_log', (0, 480, 1280, 640), 1.0)
pair('T3_workdir_self', (0, 660, 900, 854), 1.0)
print('11 令牌: canvas %s card %s soft %s paneAlt %s input %s accent %s'
      % tuple(pi.hexs(pi.spec(11)[k]) for k in ('canvas', 'card', 'soft', 'paneAlt', 'input', 'accent')))
