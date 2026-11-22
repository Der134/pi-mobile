# -*- coding: utf-8 -*-
"""P3 纠正后的令牌比对 + 工作区路径框复核。

背景（本轮新发现，FACT）：
  `adb screencap` 在本机返回的是 **Display P3** 数值（不是 sRGB）。把 spec 的 sRGB 令牌做
  sRGB→P3 换算可与真机像素**逐字节相同**（accent #1E88E5→#4286DE、ok #43A047→#5D9E52、
  error #E53935→#D3483E、codeBg #1E293B→#20293A 全部命中），中性色不受影响。
  ⇒ 直接拿真机像素与稿比色，会给**所有饱和色**制造假缺陷（accent Δ36 等）。
"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import numpy as np                        # noqa: E402
from PIL import Image                     # noqa: E402
import pi                                 # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-06-2026-10-08'
D = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\06-flat\r2'

M_SRGB = np.array([[0.4124564, 0.3575761, 0.1804375],
                   [0.2126729, 0.7151522, 0.0721750],
                   [0.0193339, 0.1191920, 0.9503041]])
M_P3 = np.array([[0.4865709, 0.2656677, 0.1982173],
                 [0.2289746, 0.6917385, 0.0792869],
                 [0.0000000, 0.0451134, 1.0439444]])
M_P3_INV = np.linalg.inv(M_P3)
M_SRGB_INV = np.linalg.inv(M_SRGB)


def _lin(c):
    c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _gam(c):
    return np.clip(np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055), 0, 1) * 255


def p3_to_srgb_arr(arr):
    """P3 数值 → sRGB 数值（与下方 srgb_to_p3 严格互逆）。"""
    lin_p3 = _lin(arr.astype(float))
    xyz = (M_P3 @ lin_p3.reshape(-1, 3).T).T
    lin_srgb = np.clip((M_SRGB_INV @ xyz.T).T, 0.0, 1.0)
    return _gam(lin_srgb).reshape(arr.shape).round().astype(np.uint8)


def srgb_to_p3(hexs):
    rgb = np.array([int(hexs[i:i + 2], 16) for i in (0, 2, 4)], float)
    p3 = M_P3_INV @ (M_SRGB @ _lin(rgb))
    return '#%02X%02X%02X' % tuple(int(round(v)) for v in _gam(p3))


# 真机截图 → sRGB（P3 纠正）
raw = np.asarray(Image.open(os.path.join(D, 'wide_engine_top.png')).convert('RGB'))
conv = Image.fromarray(p3_to_srgb_arr(raw))
conv.save(os.path.join(OUT, 'dev_wide_engine_top_sRGB.png'))
raw4 = np.asarray(Image.open(os.path.join(D, 'wide_4pane.png')).convert('RGB'))
conv4 = Image.fromarray(p3_to_srgb_arr(raw4))
conv4.save(os.path.join(OUT, 'dev_wide_4pane_sRGB.png'))
print('P3→sRGB 纠正图已存（供后续所有取色使用）')

re_ = pi.render('flat_tablet_wide_engine.png')
r4 = pi.render('flat_tablet_wide_4pane.png')
S, OFF = 2.5, 27


def cmp_point(label, render, img4, rp, off=OFF, r=8):
    cr = pi.med(render, rp[0], rp[1], 5)
    cd = pi.med(img4, int(rp[0] * S), int((rp[1] + off) * S), r)
    dd = pi.dmax(cr, cd)
    verdict = '同色' if dd <= 8 else ('近似' if dd <= 24 else '**不同**')
    print('| %s | %s | %s | %d | %s |' % (label, pi.hexs(cr), pi.hexs(cd), dd, verdict))


print('\n### 引擎页（真机 = P3 纠正后）')
print('| 探针 | 稿 | 真机(sRGB) | Δ | 判定 |')
print('|---|---|---|---|---|')
for label, rp in [('遥测块蓝', (200, 60)), ('遥测块绿', (600, 60)), ('遥测块红', (1000, 60)),
                  ('canvas 底', (640, 130)), ('运行卡底', (640, 215)), ('日志块底', (600, 595)),
                  ('工作区路径框（滚动版另测）', (400, 741))]:
    cmp_point(label, re_, conv, rp)

print('\n### 四栏页（右栏遥测小块）')
print('| 探针 | 稿 | 真机(sRGB) | Δ | 判定 |')
print('|---|---|---|---|---|')
for label, rp in [('遥测块蓝', (1020, 465)), ('遥测块绿', (1090, 465)), ('遥测块红', (1160, 465)),
                  ('会话卡底', (200, 200)), ('聊天底', (660, 500))]:
    cmp_point(label, r4, conv4, rp, off=31)
