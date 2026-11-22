"""A13③ 复核：用「真机 sRGB 直读」（不套 P3→sRGB）重算 22 套主题身份色。

背景：sweep.py:verify_theme() 误用了 to_srgb()（把 sRGB 当 P3 转），
探针多为近中性色时影响小；本脚本用正确管线复算并对照 status.json。
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402
import sweep  # noqa: E402

from PIL import Image  # noqa: E402

PROBES = [(720, 900), (720, 1500), (200, 1200), (1240, 1800), (720, 2600)]
ROWS = []


def best_family(spec, got):
    fam = [('canvas', spec['canvas']), ('pane', spec['pane']), ('paneAlt', spec['paneAlt']),
           ('card', spec['card']), ('input', spec['input']), ('soft', spec['soft'])]
    best = ('?', 999)
    for name, c in fam:
        if not c:
            continue
        d = min(ph.dmax(g, c) for g in got)
        if d < best[1]:
            best = (name, d)
    return best


def main():
    bad = 0
    for num in range(1, 23):
        p = os.path.join(ph.OUT, 'sweep_tmp', f'verify_{num:02d}.png')
        if not os.path.exists(p):
            ROWS.append((num, 'MISSING', None, None))
            bad += 1
            continue
        img = Image.open(p).convert('RGB')          # 直读（设备 = sRGB）
        got = [ph.med(img, x, y, 10) for x, y in PROBES]
        spec = sweep.SPECS[num]
        name, d = best_family(spec, got)
        st = sweep.read_json(os.path.join(ph.OUT, 'sweep', f'{num:02d}', 'status.json'))
        old = (st.get('verify') or {}).get('token'), (st.get('verify') or {}).get('delta')
        flag = '' if d <= 10 else '  <-- >10'
        if d > 10:
            bad += 1
        ROWS.append((num, spec['id'], f'{name} Δ{d}', f'旧 {old}{flag}'))
    lines = ['# A13③ 主题身份复核（正确管线：真机 sRGB 直读）', '',
             '| 套 | 主题 | 直读最佳族 Δ | status.json 旧值（to_srgb 管线） |', '|---|---|---|---|']
    for num, ident, new, old in ROWS:
        lines.append(f'| {num:02d} | {ident} | {new} | {old} |')
    txt = '\n'.join(lines) + '\n'
    with open(os.path.join(ph.OUT, 'IDENTITY-RECHECK.md'), 'w', encoding='utf-8') as f:
        f.write(txt)
    print(txt)
    print('DIFF>10 =', bad)


if __name__ == '__main__':
    main()
