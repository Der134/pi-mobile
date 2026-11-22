# -*- coding: utf-8 -*-
"""逐套差异摘要（文本表，避免逐张开图）：稿↔真机的分区色差 + 签名带差异 + 结构边界。

用法：python digest.py [phase]      phase ∈ pre(默认) | post
产出：DIFF-DIGEST-<phase>.md
"""
import io
import os
import sys

from PIL import Image, ImageChops, ImageStat

import cmp as C
import pi

PHASE = (sys.argv[1] if len(sys.argv) > 1 else 'pre')
if PHASE == 'post':
    _orig_outdir = pi.outdir

    def outdir(n):
        d = os.path.join(_orig_outdir(n), 'post')
        return d
    pi.outdir = outdir


def devimg(n, kind):
    return os.path.join(pi.outdir(n), kind + '.png')


def diff_ratio(a, b, box=None):
    ca = a.crop(box) if box else a
    cb = b.crop(box) if box else b
    h = ImageChops.difference(ca, cb).convert('L').histogram()
    return round(sum(h[24:]) / float(ca.width * ca.height), 4)


def mean_delta(a, b, box):
    sa = ImageStat.Stat(a.crop(box)).mean
    sb = ImageStat.Stat(b.crop(box)).mean
    return round(max(abs(sa[i] - sb[i]) for i in range(3)), 1)


def signature_band(img, h=96):
    return img.crop((0, 0, img.width, min(h, img.height)))


def run():
    lines = ['# 逐套差异摘要（phase=%s）' % PHASE,
             '',
             '| 套 | 4pane 整体Δ | 4pane 最差区 | 引擎页 整体Δ | 签名带 Δ | 签名带 稿/机 均色 | 结论 |',
             '|---|---|---|---|---|---|---|']
    for n in pi.SWEEP:
        s = pi.spec(n)
        try:
            r4, d4, off4 = C.load_pair(n, 'wide_4pane')
            re_, de, offe = None, None, None
            import sheet as SH
            re_, de, offe = SH.content_pair(n, 'wide_engine')
        except Exception as e:                                   # noqa: BLE001
            lines.append('| %02d %s | ERR %r | | | | | |' % (n, s['id'], e))
            continue
        if r4 is None or re_ is None:
            lines.append('| %02d %s | MISSING | | | | | |' % (n, s['id']))
            continue
        o4 = diff_ratio(r4, d4)
        oe = diff_ratio(re_, de)
        # 最差区（4x3 网格）
        worst = (-1, None)
        for j in range(3):
            for i in range(4):
                box = (i * r4.width // 4, j * r4.height // 3,
                       (i + 1) * r4.width // 4, (j + 1) * r4.height // 3)
                v = diff_ratio(r4, d4, box)
                if v > worst[0]:
                    worst = (v, box)
        sr, sd = signature_band(re_), signature_band(de)
        osig = diff_ratio(sr, sd)
        mr = ImageStat.Stat(sr).mean
        md = ImageStat.Stat(sd).mean
        verdict = '结构差异大' if osig > 0.25 else ('chrome 差异' if osig > 0.10 else '接近')
        lines.append('| %02d %s | %.3f | %.3f @%s | %.3f | %.3f | #%02X%02X%02X / #%02X%02X%02X | %s |' % (
            n, s['id'], o4, worst[0], worst[1], oe, osig,
            int(mr[0]), int(mr[1]), int(mr[2]), int(md[0]), int(md[1]), int(md[2]), verdict))
    txt = '\n'.join(lines)
    p = os.path.join(pi.OUT, 'DIFF-DIGEST-%s.md' % PHASE)
    io.open(p, 'w', encoding='utf-8').write(txt)
    print(txt)
    print('\nsaved', p)


if __name__ == '__main__':
    run()
