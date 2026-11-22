# 静态配色审计：theme_specs.dart 令牌值 ↔ 官方渲染图取色
import io
import os
import re
import statistics
from collections import Counter

from PIL import Image

SPEC = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'
RENDERS = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\palette-audit-2026-10-08'
os.makedirs(OUT, exist_ok=True)

s = io.open(SPEC, encoding='utf-8').read()

# 1) 提取每个主题块：id + 关键色
blocks = re.split(r'\n\s*PiThemeSpec\(', s)
themes = {}
for b in blocks[1:]:
    idm = re.search(r"id:\s*'([a-z0-9]+)'", b)
    if not idm:
        continue
    tid = idm.group(1)
    def col(key):
        m = re.search(r'\b%s:\s*(?:const\s+)?Color\(0x([0-9A-Fa-f]{8})\)' % key, b)
        if m:
            return m.group(1).upper()
        m = re.search(r'\b%s:\s*0x([0-9A-Fa-f]{8})' % key, b)
        return m.group(1).upper() if m else None
    themes[tid] = {k: col(k) for k in ('canvas', 'pane', 'paneAlt', 'card', 'cardAlt', 'input',
                                       'accent', 'accentStrong', 'accentSoft', 'text', 'text2',
                                       'border', 'codeBg')}

print('解析到 %d 套主题令牌' % len(themes))


def hx(c):
    return '#%02X%02X%02X' % c


def med(img, cx, cy, r=4):
    px = img.convert('RGB').load()
    v = [px[x, y] for x in range(cx - r, cx + r + 1) for y in range(cy - r, cy + r + 1)
         if 0 <= x < img.width and 0 <= y < img.height]
    return tuple(int(statistics.median(c[i] for c in v)) for i in range(3))


def hist(img, box, skip_light=True):
    px = img.convert('RGB').load()
    c = Counter()
    for y in range(box[1], box[3], 2):
        for x in range(box[0], box[2], 2):
            p = px[x, y]
            if skip_light and sum(p) > 740:
                continue
            c[(p[0] // 8 * 8, p[1] // 8 * 8, p[2] // 8 * 8)] += 1
    return c.most_common(3)


def delta(a, b):
    return max(abs(a[i] - b[i]) for i in range(3))


rows = []
for tid, tk in sorted(themes.items()):
    files = [f for f in os.listdir(RENDERS) if f.startswith(tid + '_') and f.endswith('_4pane.png')]
    if not files:
        files = [f for f in os.listdir(RENDERS) if f.startswith(tid + '_') and 'tablet' in f]
    if not files:
        rows.append((tid, 'no-render', '', '', '', ''))
        continue
    img = Image.open(os.path.join(RENDERS, sorted(files)[0])).convert('RGB')
    w, h = img.size
    # 关键区域（按 1280x854 版式等比缩放）
    sx, sy = w / 1280.0, h / 854.0

    def P(x, y):
        return med(img, int(x * sx), int(y * sy))

    # 更可靠的探针（1280x854 版式）：
    #   canvas → 会话栏下方空白区；card → 助手卡底；accent → 引擎栏主按钮（各主题都是强调实底）；
    #   pane   → 引擎栏最左侧的栏内边距（卡片之外）。
    r_bg = P(200, 780)
    r_card = P(700, 575)
    r_accent = P(1100, 682)
    r_pane = P(988, 430)

    t_bg = tk.get('canvas')
    t_card = tk.get('card')
    t_accent = tk.get('accent')
    t_pane = tk.get('pane')

    def to_col(hxstr):
        if not hxstr:
            return None
        return (int(hxstr[2:4], 16), int(hxstr[4:6], 16), int(hxstr[6:8], 16))

    d_bg = delta(r_bg, to_col(t_bg)) if t_bg else -1
    d_card = delta(r_card, to_col(t_card)) if t_card else -1
    # 主按钮在部分主题用 accentStrong（更深一档）：取两者较小值，避免误报。
    da = delta(r_accent, to_col(tk['accent'])) if tk.get('accent') else -1
    ds = delta(r_accent, to_col(tk['accentStrong'])) if tk.get('accentStrong') else 999
    d_accent = min(da, ds)
    d_pane = delta(r_pane, to_col(t_pane)) if t_pane else -1
    rows.append((tid, hx(r_bg), hx(r_card), hx(r_accent), hx(r_pane),
                 'bgΔ%d cardΔ%d btnΔ%d(accent%d/strong%d) paneΔ%d' % (d_bg, d_card, d_accent, da, ds, d_pane)))

with io.open(OUT + r'\palette.tsv', 'w', encoding='utf-8', newline='\n') as f:
    f.write('theme\trender_bg\trender_card\trender_accent\trender_pane\tdeltas\n')
    for r in rows:
        f.write('\t'.join(str(x) for x in r) + '\n')

print('%-16s %-9s %-9s %-9s %-9s %s' % ('theme', 'ren_bg', 'ren_card', 'ren_accent', 'ren_pane', 'Δ(令牌口径)'))
for r in rows:
    print('%-16s %-9s %-9s %-9s %-9s %s' % r)
print('saved', OUT + r'\palette.tsv')
