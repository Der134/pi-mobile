# -*- coding: utf-8 -*-
"""engine / portrait 两类视口的**归一化比对**（台账 S1：这两类稿不含 rail）。

真机内容列（实测）：横屏 x 251..3140px（1156dp）、竖屏 x 251..2075px（730dp）；
稿 canvas：横屏 1280dp、竖屏 854dp ⇒ **宽度归一化**（1.107× / 1.170×），不做逐像素恒等断言。
竖直方向：App 内容在状态栏之下（横屏 78px / 竖屏 115px）。

用法：
  python norm_pair.py <NN> <engine|portrait> [phase]        产出 <kind>_norm_pair.png + 探针表
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

import pi
from p3cmp import p3_to_srgb

N = int(sys.argv[1]) if len(sys.argv) > 1 else 0
KIND = sys.argv[2] if len(sys.argv) > 2 else 'engine'
PHASE = sys.argv[3] if len(sys.argv) > 3 else 'r2'
OUTROOT = r'F:\workspace\pi-mobile\_scratch'
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'

SPEC = {
    'engine': dict(rid='tablet_wide_engine', col=(251, 3140), top=78, dw=1280, dh=854),
    'portrait': dict(rid='tablet_portrait', col=(251, 2075), top=115, dw=854, dh=1280),
}


def load_norm(n):
    """返回 (稿, 真机归一化到稿尺寸)。"""
    k = SPEC[KIND]
    ren = pi.render('%s_%s.png' % (pi.spec(n)['id'], k['rid']))
    devp = os.path.join(pi.outdir(n), PHASE, {'engine': 'wide_engine', 'portrait': 'portrait'}[KIND] + '.png')
    if ren is None or not os.path.exists(devp):
        return None, None
    dev = p3_to_srgb(devp)
    x0, x1 = k['col']
    col = dev.crop((x0, k['top'], x1, dev.size[1]))
    return ren, col.resize((k['dw'], int(col.height * k['dw'] / col.width)), Image.LANCZOS)


def main():
    ren, dev = load_norm(N)
    if ren is None:
        print('!! 缺图')
        return
    W = ren.width
    H = min(ren.height, dev.height)
    d = os.path.join(OUTROOT, 'ui-plan-%02d-2026-10-09' % N)
    os.makedirs(d, exist_ok=True)
    # 并排
    sheet = Image.new('RGB', (W * 2 + 24, H + 28), (245, 245, 245))
    dr = ImageDraw.Draw(sheet)
    lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 16)
    dr.text((6, 8), 'RENDER 稿 %s' % KIND, font=lab, fill=(190, 0, 0))
    dr.text((W + 30, 8), 'DEVICE %02d（内容列归一化）' % N, font=lab, fill=(0, 0, 190))
    sheet.paste(ren.crop((0, 0, W, H)), (0, 26))
    sheet.paste(dev.crop((0, 0, W, H)), (W + 24, 26))
    p = os.path.join(d, '%s_norm_full.png' % KIND)
    sheet.save(p)
    print('saved', p, sheet.size)

    # 分区色差（6×4）
    def med(im, box):
        sub = im.crop(box)
        px = sub.load()
        cx, cy = sub.width // 2, sub.height // 2
        r = max(2, min(sub.width, sub.height) // 6)
        vals = sorted(px[x, y] for x in range(max(0, cx - r), min(sub.width, cx + r + 1))
                      for y in range(max(0, cy - r), min(sub.height, cy + r + 1)))
        return vals[len(vals) // 2]

    rows = []
    for j in range(4):
        for i in range(6):
            box = (i * W // 6, j * H // 4, (i + 1) * W // 6, (j + 1) * H // 4)
            a, b = med(ren, box), med(dev.crop((0, 0, W, H)), box)
            rows.append((pi.dmax(a, b), j, i, box, a, b))
    rows.sort(reverse=True)
    print('| Δ | 区 | 稿 | 真机(归一化) |')
    print('|---|---|---|---|')
    for dd, j, i, box, a, b in rows[:8]:
        print('| %d | #%d%d %s | %s | %s |' % (dd, j, i, box, pi.hexs(a), pi.hexs(b)))


if __name__ == '__main__':
    main()
