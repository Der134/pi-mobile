# -*- coding: utf-8 -*-
"""PA19（A13 第三期分层抽样·比对侧）：真机 3200×2136 ↔ 设计稿 1280×854（2.5×，P3→sRGB）逐点中位数比对。

方法沿用既有口径：设计稿按 P3→sRGB 校正；两侧同名采样点各取 5×5 中位数；报 Δ（RGB 欧氏距离）。
采样点按**四窗格布局的结构锚点**取（与稿同位置）：左栏标题/卡片底、中栏气泡、右栏卡片、页头等。"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import med, p3_to_srgb  # noqa: E402

SHOTS = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots'
RENDERS = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa19.txt'
SCALE = 2.5

# 采样点：稿坐标（1280×854）
PROBES = {
    'rail 底':        (30, 400),
    '左栏卡片底':      (150, 300),
    '左栏卡片2底':     (150, 500),
    '中栏页头':        (620, 60),
    '中栏气泡底':      (900, 300),
    '中栏空白画布':    (700, 700),
    '右栏卡片底':      (1100, 300),
    '右栏卡片2底':     (1100, 500),
    '右栏按钮底':      (1100, 700),
    '右下角画布':      (1240, 830),
}


def main(themes):
    lines = ['=== PA19 A13 第三期抽样比对（4pane；2.5×；P3→sRGB；5×5 中位数）===',
             '%-13s %8s %8s %8s %8s %8s %8s %8s' % ('theme', 'n', 'Δmed', 'Δmax', 'rail', 'pane', 'bubble', 'btn')]
    summary = []
    for tid in themes:
        dev_p = os.path.join(SHOTS, 'a13_%s_4pane.png' % tid)
        ren_p = os.path.join(RENDERS, '%s_tablet_wide_4pane.png' % tid)
        if not (os.path.exists(dev_p) and os.path.exists(ren_p)):
            lines.append('%-13s 缺图（dev=%s ren=%s）' % (tid, os.path.exists(dev_p), os.path.exists(ren_p)))
            continue
        dev = Image.open(dev_p).convert('RGB')
        ren = p3_to_srgb(ren_p)
        if dev.size != (3200, 2136):
            lines.append('%-13s 真机图尺寸异常 %s' % (tid, dev.size))
            continue
        ds = []
        per = {}
        for name, (x, y) in PROBES.items():
            d = med(dev, int(x * SCALE), int(y * SCALE))
            r = med(ren, x, y)
            dd = sum((a - b) ** 2 for a, b in zip(d, r)) ** 0.5
            ds.append(dd)
            per[name] = dd
        ds_sorted = sorted(ds)
        dmed = ds_sorted[len(ds_sorted) // 2]
        dmax = ds_sorted[-1]
        summary.append((tid, dmed, dmax, per))
        lines.append('%-13s %8d %8.1f %8.1f %8.1f %8.1f %8.1f %8.1f' % (
            tid, len(PROBES), dmed, dmax, per['rail 底'], per['中栏气泡底'], per['中栏空白画布'], per['右栏按钮底']))
    if summary:
        meds = sorted(s[1] for s in summary)
        lines.append('')
        lines.append('Δmed 汇总：中位 %.1f；最小 %.1f（%s）；最大 %.1f（%s）；样本 %d 套' % (
            meds[len(meds) // 2], meds[0], min(summary, key=lambda s: s[1])[0],
            meds[-1], max(summary, key=lambda s: s[1])[0], len(summary)))
        lines.append('判据（既有口径）：Δ≤10 = 同色；Δ10–25 = 可辨但不显著；Δ>25 = 显著偏差')
        bad = [s for s in summary if s[1] > 25]
        lines.append('Δmed>25 的主题：%s' % ([b[0] for b in bad] or '无'))
    io.open(OUT, 'w', encoding='utf-8').write('\n'.join(lines))
    print('WROTE', OUT)
    for l in lines:
        print(l)


if __name__ == '__main__':
    ids = sys.argv[1:] or ['bento', 'neubrutalism', 'flat', 'oled', 'dense', 'aurora', 'pipoc', 'pipog']
    main(ids)
