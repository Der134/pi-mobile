# -*- coding: utf-8 -*-
"""PA20（A13 抽样·配色覆盖，布局无关）：稿的主色在真机图里是否存在（Δ≤10）。

为什么不用固定采样点：真机与稿的**列宽比例与场景内容都不同**（真机空会话 vs 稿有对话），
逐点比对得到的 Δ 无意义（首轮实测 pipog Δmed=376 即为伪值）。配色目标可用「主色集合覆盖」判定：
把稿量化取前 N 主色（占比 ≥1%），在真机图的颜色直方图里找 Δ≤10 的匹配，报加权覆盖率。"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa: E402

SHOTS = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots'
RENDERS = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa20.txt'
Q = 8          # 颜色量化步长（每通道）
MIN_SHARE = 0.01
TOPN = 8


def hist(im, q=Q):
    px = im.resize((min(im.width, 640), min(im.height, 640))).convert('RGB').getdata()
    h = {}
    for r, g, b in px:
        k = (r // q * q, g // q * q, b // q * q)
        h[k] = h.get(k, 0) + 1
    tot = sum(h.values())
    return [(k, v / tot) for k, v in sorted(h.items(), key=lambda x: -x[1])]


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def main(ids):
    lines = ['=== PA20 A13 抽样·配色覆盖（Δ≤10 视为同色；稿前 8 主色各占比 ≥1%%）===',
             '%-13s %5s %9s %7s  缺失主色' % ('theme', '主色数', '覆盖率', '真机主色')]
    rows = []
    for tid in ids:
        dp = os.path.join(SHOTS, 'a13_%s_4pane.png' % tid)
        rp = os.path.join(RENDERS, '%s_tablet_wide_4pane.png' % tid)
        if not (os.path.exists(dp) and os.path.exists(rp)):
            lines.append('%-13s 缺图' % tid)
            continue
        ren = p3_to_srgb(rp)
        dev = Image.open(dp).convert('RGB')
        rh = [(c, s) for c, s in hist(ren) if s >= MIN_SHARE][:TOPN]
        dh = hist(dev)
        hit_w = miss = 0.0
        missing = []
        for c, s in rh:
            if any(dist(c, c2) <= 10 for c2, _ in dh[:60]):
                hit_w += s
            else:
                miss += s
                missing.append('#%02X%02X%02X(%.0f%%)' % (c[0], c[1], c[2], s * 100))
        cov = hit_w / max(1e-9, hit_w + miss)
        rows.append((tid, len(rh), cov, len(dh), missing))
        lines.append('%-13s %5d %8.0f%% %7d  %s' % (tid, len(rh), cov * 100, len(dh),
                                                    ' '.join(missing[:4]) if missing else '—'))
    if rows:
        covs = sorted(r[2] for r in rows)
        lines.append('')
        lines.append('覆盖率：中位 %.0f%%；最低 %.0f%%（%s）；最高 %.0f%%（%s）；样本 %d 套' % (
            covs[len(covs) // 2] * 100, covs[0] * 100, min(rows, key=lambda r: r[2])[0],
            covs[-1] * 100, max(rows, key=lambda r: r[2])[0], len(rows)))
        lines.append('判据：覆盖率 ≥90%% = 配色基本一致；70–90%% = 有 0–1 个主色缺失；<70%% = 显著不一致')
        bad = [r for r in rows if r[2] < 0.9]
        lines.append('覆盖率 <90%% 的主题：%s' % (['%s(%.0f%%)' % (b[0], b[2] * 100) for b in bad] or '无'))
    io.open(OUT, 'w', encoding='utf-8').write('\n'.join(lines))
    print('WROTE', OUT)


if __name__ == '__main__':
    main(sys.argv[1:] or ['bento', 'swiss', 'glass', 'neubrutalism', 'exaggerated', 'flat', 'dimensional',
                          'softui', 'oled', 'hero', 'feature', 'story', 'executive', 'dense', 'organic',
                          'memphis', 'vaporwave', 'aurora', 'brutalism', 'skeuomorphic', 'pipoc', 'pipog'])
