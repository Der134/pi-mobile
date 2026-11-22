"""手机侧 22×7 比对：稿（直读 sRGB）↔ 真机（P3→sRGB）。

指标：
  ① 主色覆盖率 —— 稿前 8 主色（各 ≥1%）在真机图中 Δ≤10 命中的占比（布局无关，沿用平板口径）；
  ② 令牌命中 —— 该套 canvas / pane / accent 在真机图中是否出现（Δ≤10）；
  ③ 页面健全性 —— 非白像素比 > 0（防整页空白）。
输出：`_scratch/phone-closeout-2026-10-10/COMPARE.md`。
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402
import sweep  # noqa: E402

VIEWS = ['phone_portrait_chat', 'phone_portrait_engine', 'phone_portrait_settings',
         'phone_portrait_mcp_hub', 'phone_portrait_mcp_drawer', 'phone_portrait_mcp_oauth',
         'phone_landscape']
SUBDIR = {'phone_portrait_chat': 'chat', 'phone_portrait_engine': 'engine',
          'phone_portrait_settings': 'settings', 'phone_portrait_mcp_hub': 'hub',
          'phone_portrait_mcp_drawer': 'drawer', 'phone_portrait_mcp_oauth': 'oauth',
          'phone_landscape': 'landscape'}
TOL = 10


def arr(img):
    return np.asarray(img.convert('RGB')).astype(np.int16)


def top_colors(a, n=8, min_frac=0.01):
    """量化到 4 级后取前 n 主色（返回 [(rgb, frac)]）。"""
    q = (a // 4 * 4).reshape(-1, 3)
    key = q[:, 0].astype(np.int32) * 65536 + q[:, 1].astype(np.int32) * 256 + q[:, 2]
    vals, counts = np.unique(key, return_counts=True)
    order = np.argsort(-counts)[:n * 3]
    tot = q.shape[0]
    out = []
    for i in order:
        frac = counts[i] / tot
        if frac < min_frac:
            continue
        k = int(vals[i])
        out.append(((k >> 16) & 255, (k >> 8) & 255, k & 255, float(frac)))
        if len(out) >= n:
            break
    return out


def has_color(a, c, tol=TOL):
    return bool((np.abs(a - np.array(c, dtype=np.int16)).max(axis=2) <= tol).any())


def coverage(render_path, dev_arr):
    ren = arr(Image.open(render_path))
    tops = top_colors(ren)
    hit = sum(f for (r, g, b, f) in tops if has_color(dev_arr, (r, g, b)))
    return round(100 * hit, 1), [(ph.hexs((r, g, b)), round(f, 3)) for (r, g, b, f) in tops]


def assert_device_srgb():
    """手机（PMA110/ColorOS）截图为 **sRGB**（PNG 带 `srgb` 标记、raw 像素 = 规格逐字节）⇒ 直读。

    用两个已知锚点自证（2026-10-10 实测）：bento oauth 边框 = `#1E56D0`（spec accent）；
    skeuo 团队徽标 = `#D4AF37`（spec accent）。若此处不成立，说明设备色彩空间变了，
    必须先查清再比色（平板 Xiaomi 为 P3，与本机不同 —— 见 LESSONS）。
    """
    anchors = [('sweep/01/phone_portrait_mcp_oauth.png', (500, 1076), (0x1E, 0x56, 0xD0)),
               ('sweep/20/phone_portrait_chat.png', (928, 288), (0xD4, 0xAF, 0x37))]
    bad = []
    for rel, (x, y), want in anchors:
        p = os.path.join(ph.OUT, rel.replace('/', os.sep))
        px = Image.open(p).convert('RGB').getpixel((x, y))
        if not isinstance(px, tuple):
            raise SystemExit(f'DEVICE-GAMUT-CHECK-FAIL: {rel} 像素类型异常 {px!r}')
        got = (int(px[0]), int(px[1]), int(px[2]))
        d = max(abs(got[i] - want[i]) for i in range(3))
        if d > 2:
            bad.append((rel, x, y, ph.hexs(got), ph.hexs(want), d))
    if bad:
        raise SystemExit(f'DEVICE-GAMUT-CHECK-FAIL: {bad}')
    return True


def main():
    assert_device_srgb()
    lines = []
    L = lines.append
    L('# 手机侧 22×7 比对（稿直读 ↔ 真机直读，双方都是 sRGB）')
    L('')
    L('> 稿 = `UI-Design-Gemini/renders/<id>_phone_*.png`（**直读**，LESSONS L56）；')
    L('> 真机 = `_scratch/phone-closeout-2026-10-10/sweep/NN/<view>.png`（**直读**）。')
    L('> ⚠️ 该手机 screencap 是 sRGB（PNG `srgb` 标记 + raw=规格逐字节；锚点自证见 compare.py）；')
    L('> **不得**套用平板的 P3→sRGB 管线（那会把 #1E56D0 转成 #0057D8，制造假差异）。')
    L('> 口径：手机稿无系统状态栏、无 App 底部导航，且真机页面结构随主题签名变化 ⇒ **只比令牌与健全性**，')
    L('> 「稿有/机无」与「机有/稿无」一律记为 chrome 差异（不计缺陷）。')
    L('')
    L('| 套 | 主题 | 视图 | 主色覆盖率 | 稿前 3 主色 | canvas | pane | accent | 非白比 |')
    L('|---|---|---|---|---|---|---|---|---|')
    summary = {}
    for num in range(1, 23):
        spec = sweep.SPECS[num]
        d = os.path.join(sweep.SWEEP, f'{num:02d}')
        for view in VIEWS:
            sub = SUBDIR[view]
            dev_p = os.path.join(d, f'{view}.png')
            ren_p = os.path.join(ph.REND, f'{spec["id"]}_{view}.png')
            if not (os.path.exists(dev_p) and os.path.exists(ren_p)):
                L(f'| {num:02d} | {spec["id"]} | {sub} | — | — | — | — | — | — |')
                summary.setdefault(num, {})[sub] = None
                continue
            dev = Image.open(dev_p).convert('RGB')      # 直读（本机截图 = sRGB，见 assert_device_srgb）
            a = arr(dev)
            cov, tops = coverage(ren_p, a)
            c_can = '✓' if spec['canvas'] and has_color(a, spec['canvas']) else '✗'
            c_pane = '✓' if spec['pane'] and has_color(a, spec['pane']) else '✗'
            c_acc = '✓' if spec['accent'] and has_color(a, spec['accent']) else '✗'
            nw = ph.nonwhite(dev)
            L(f'| {num:02d} | {spec["id"]} | {sub} | {cov}% | '
              f'{", ".join(t[0] for t in tops[:3])} | {c_can} | {c_pane} | {c_acc} | {nw} |')
            summary.setdefault(num, {})[sub] = {'cov': cov, 'canvas': c_can, 'pane': c_pane,
                                                'accent': c_acc, 'nonwhite': nw}
    L('')
    L('## 汇总')
    L('')
    L('| 套 | 主题 | 覆盖率中位 | canvas 命中 | pane 命中 | accent 命中 | 视图数 |')
    L('|---|---|---|---|---|---|---|')
    for num in range(1, 23):
        spec = sweep.SPECS[num]
        vals = [v for v in summary.get(num, {}).values() if v]
        if not vals:
            L(f'| {num:02d} | {spec["id"]} | — | — | — | — | 0 |')
            continue
        covs = sorted(v['cov'] for v in vals)
        med = covs[len(covs) // 2]
        L(f'| {num:02d} | {spec["id"]} | {med}% | '
          f'{sum(1 for v in vals if v["canvas"] == "✓")}/{len(vals)} | '
          f'{sum(1 for v in vals if v["pane"] == "✓")}/{len(vals)} | '
          f'{sum(1 for v in vals if v["accent"] == "✓")}/{len(vals)} | {len(vals)} |')

    out = os.path.join(ph.OUT, 'COMPARE.md')
    try:
        with open(out, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines) + '\n')
    except OSError:
        pass
    print('\n'.join(lines[-30:]))


if __name__ == '__main__':
    main()
