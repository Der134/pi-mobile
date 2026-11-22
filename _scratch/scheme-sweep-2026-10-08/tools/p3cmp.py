# -*- coding: utf-8 -*-
"""通用「稿 ↔ 真机」取色比对（**P3 纠正**）：python p3cmp.py <NN> [phase]

背景：真机 `screencap` 是 Display P3，稿是 sRGB ⇒ 必须先把真机图 P3→sRGB 再比色，
否则所有饱和色都会出假缺陷（见 DIFF-LEDGER §1 S5 / LESSONS L27）。

用法示例：python p3cmp.py 07 r2fix
"""
import os
import sys

import numpy as np
from PIL import Image

import pi

N = 0                              # 由 main() 设定；import 本模块（取 p3_to_srgb）时不留副作用
PHASE = 'r2fix'
D = ''                            # 由 main() 设为 <NN>-<id>/<phase>
S = pi.SCALE                       # 2.5
OFF_LAND = 31                      # 横屏状态栏偏移（dp）
OFF_PORT = 46

M_SRGB = np.array([[0.4124564, 0.3575761, 0.1804375],
                   [0.2126729, 0.7151522, 0.0721750],
                   [0.0193339, 0.1191920, 0.9503041]])
M_P3 = np.array([[0.4865709, 0.2656677, 0.1982173],
                 [0.2289746, 0.6917385, 0.0792869],
                 [0.0000000, 0.0451134, 1.0439444]])
M_SRGB_INV = np.linalg.inv(M_SRGB)


def _lin(c):
    c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _gam(c):
    c = np.clip(c, 0, 1)
    return np.clip(np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055), 0, 1) * 255


def p3_to_srgb(path):
    arr = np.asarray(Image.open(path).convert('RGB')).astype(float)
    lin = _lin(arr)
    xyz = (M_P3 @ lin.reshape(-1, 3).T).T
    srgb = np.clip((M_SRGB_INV @ xyz.T).T, 0, 1)
    return Image.fromarray(_gam(srgb).reshape(arr.shape).round().astype(np.uint8))


def med(im, x, y, r=6):
    px = im.load()
    xs = range(max(0, int(x - r)), min(im.size[0], int(x + r + 1)))
    ys = range(max(0, int(y - r)), min(im.size[1], int(y + r + 1)))
    vals = [px[a, b] for a in xs for b in ys]
    vals.sort()
    return vals[len(vals) // 2]


def pair_probe(kind, probes):
    """probes: [(label, x_dp, y_dp)]，坐标为稿坐标（dp）。"""
    rid = {'4pane': 'tablet_wide_4pane', 'engine': 'tablet_wide_engine',
           'portrait': 'tablet_portrait'}[kind]
    ren = pi.render('%s_%s.png' % (pi.spec(N)['id'], rid))
    devp = os.path.join(D, {'4pane': 'wide_4pane', 'engine': 'wide_engine',
                            'portrait': 'portrait'}[kind] + '.png')
    if ren is None or not os.path.exists(devp):
        print('!! 缺图：%s / %s' % (rid, devp))
        return
    dev = p3_to_srgb(devp)
    off = OFF_PORT if kind == 'portrait' else OFF_LAND
    print('### %s（真机已 P3→sRGB）' % kind)
    print('| 探针 | 稿 | 真机(sRGB) | Δ | 判定 |')
    print('|---|---|---|---|---|')
    for label, x, y in probes:
        cr = med(ren, x, y, 5)
        cd = med(dev, x * S, (y + off) * S, 8)
        dd = pi.dmax(cr, cd)
        verdict = '同色' if dd <= 8 else ('近似' if dd <= 24 else '**不同**')
        print('| %s | %s | %s | %d | %s |' % (label, pi.hexs(cr), pi.hexs(cd), dd, verdict))


if __name__ == '__main__':
    N = int(sys.argv[1])
    PHASE = sys.argv[2] if len(sys.argv) > 2 else 'r2fix'
    D = os.path.join(pi.outdir(N), PHASE)
    print('# %02d %s · P3 纠对比色（phase=%s）' % (N, pi.spec(N)['id'], PHASE))
    pair_probe('engine', [
        ('遥测块1', 200, 60), ('遥测块2', 600, 60), ('遥测块3', 1000, 60),
        ('canvas 底', 640, 130), ('运行卡底', 640, 215), ('KPI 卡底', 200, 320),
        ('日志块底', 600, 595), ('工作区路径框', 400, 741),
    ])
    pair_probe('4pane', [
        ('rail 底', 38, 400), ('会话栏 pane', 200, 700), ('会话卡 card', 200, 620),
        ('聊天栏底', 660, 500), ('输入区底', 660, 795), ('页头底', 660, 45),
        ('模型键', 420, 60), ('引擎栏页头', 1120, 60), ('遥测小块1', 1020, 465),
    ])
    pair_probe('portrait', [
        ('canvas 底', 427, 600), ('卡底', 427, 300),
    ])
