# -*- coding: utf-8 -*-
"""单套深度复核包：R1 结构并排 / R2 控件放大 / R3 文字 1:1 / R4 令牌采样表。

用法：python review.py <NN> [phase]      phase ∈ check(默认) | post | ''(改前)
产出：<NN>-<id>/review/R1_structure.png … R4_tokens.txt
"""
import io
import os
import sys

from PIL import Image, ImageDraw, ImageStat

import pi

PHASE = sys.argv[2] if len(sys.argv) > 2 else 'check'
N = int(sys.argv[1])


def devdir():
    d = pi.outdir(N)
    return os.path.join(d, PHASE) if PHASE else d


def outdir():
    d = os.path.join(pi.outdir(N), 'review')
    os.makedirs(d, exist_ok=True)
    return d


def pair(kind, rbox, dbox, scale=1.0, label=''):
    """返回 (稿裁切, 机裁切) 同尺寸。dbox 用 dp 坐标（自动 ×2.5 + 状态栏偏移）。"""
    rid = {'4pane': 'tablet_wide_4pane', 'engine': 'tablet_wide_engine',
           'portrait': 'tablet_portrait'}[kind]
    r = pi.render('%s_%s.png' % (pi.spec(N)['id'], rid))
    dp = os.path.join(devdir(), {'4pane': 'wide_4pane', 'engine': 'wide_engine',
                                 'portrait': 'portrait'}[kind] + '.png')
    d = Image.open(dp).convert('RGB')
    rc = r.crop(rbox)
    if dbox is None:
        off = 31 if kind != 'portrait' else 46
        dx1, dy1, dx2, dy2 = rbox
        dc = d.crop((int(dx1 * 2.5), int((dy1 + off) * 2.5), int(dx2 * 2.5), int((dy2 + off) * 2.5)))
    else:
        dc = d.crop(dbox)
    dc = dc.resize(rc.size, Image.LANCZOS)
    if scale != 1.0:
        sz = (int(rc.width * scale), int(rc.height * scale))
        rc = rc.resize(sz, Image.LANCZOS)
        dc = dc.resize(sz, Image.LANCZOS)
    return rc, dc


def stack(pairs, title, path, sep=6):
    W = max(max(a.width, b.width) for a, b in pairs) + 16
    H = sum(a.height + 14 for a, b in pairs) + 26
    img = Image.new('RGB', (W, H), (240, 240, 240))
    dr = ImageDraw.Draw(img)
    dr.text((6, 6), title, fill=(0, 0, 0))
    y = 22
    for a, b in pairs:
        dr.text((6, y + a.height // 2 - 5), 'R', fill=(190, 0, 0))
        img.paste(a, (14, y))
        dr.text((6, y + a.height + 2), 'D', fill=(0, 0, 190))
        img.paste(b, (14, y + a.height + 6))
        y += a.height * 2 + 20
    img.save(path)
    return path


def R1():
    r, d = pair('4pane', (0, 0, 1280, 823), None, 0.55)
    img = Image.new('RGB', (r.width + d.width + 24, r.height + 26), (240, 240, 240))
    dr = ImageDraw.Draw(img)
    dr.text((6, 6), 'R1 结构：左=稿 右=真机（05 %s）' % PHASE, fill=(0, 0, 0))
    img.paste(r, (6, 20))
    img.paste(d, (r.width + 18, 20))
    p = os.path.join(outdir(), 'R1_structure.png')
    img.save(p)
    return p


def R2():
    """控件区放大：页头两行 / 引擎栏四按钮 / 会话栏顶部 / 输入区。"""
    pairs = [
        pair('4pane', (345, 20, 975, 100), None, 1.4),      # 页头两行
        pair('4pane', (960, 690, 1280, 830), None, 1.6),    # 引擎栏四按钮
        pair('4pane', (76, 20, 345, 120), None, 1.8),       # 会话栏顶部（新建/搜索）
        pair('4pane', (345, 760, 975, 823), None, 1.6),     # 输入区
    ]
    return stack(pairs, 'R2 控件放大（上=稿 下=真机）', os.path.join(outdir(), 'R2_controls.png'))


def R3():
    pairs = [
        pair('engine', (0, 0, 1280, 90), None, 1.0),        # 签名块 1:1
        pair('4pane', (345, 20, 700, 100), None, 2.0),      # 标题 + 模型键
        pair('4pane', (960, 100, 1280, 200), None, 2.0),    # 运行时卡
    ]
    return stack(pairs, 'R3 文字 1:1（上=稿 下=真机）', os.path.join(outdir(), 'R3_text.png'))


PROBES = [
    ('rail 底', 38, 400), ('会话栏 pane', 200, 700), ('会话卡 card', 200, 200),
    ('聊天栏底', 660, 500), ('输入区底', 660, 790),
    ('引擎栏页头底', 1120, 60), ('引擎栏卡 card', 1120, 180), ('模型键 accent', 400, 60),
]


def R4():
    lines = ['# R4 令牌采样（%s，05 %s）' % (pi.spec(N)['id'], PHASE),
             '', '| 探针 | 稿 | 真机 | Δ | 判定 |', '|---|---|---|---|---|']
    d = Image.open(os.path.join(devdir(), 'wide_4pane.png')).convert('RGB')
    off = 31
    for label, x, y in PROBES:
        r = pi.render('%s_tablet_wide_4pane.png' % pi.spec(N)['id'])
        cr = pi.med(r, x, y, 5)
        cd = pi.med(d, int(x * 2.5), int((y + off) * 2.5), 8)
        dd = pi.dmax(cr, cd)
        verdict = '同色' if dd <= 8 else ('近似' if dd <= 24 else '**不同**')
        lines.append('| %s | %s | %s | %d | %s |' % (label, pi.hexs(cr), pi.hexs(cd), dd, verdict))
    txt = '\n'.join(lines)
    p = os.path.join(outdir(), 'R4_tokens.txt')
    io.open(p, 'w', encoding='utf-8').write(txt)
    return p


if __name__ == '__main__':
    print(R1())
    print(R2())
    print(R3())
    print(R4())
