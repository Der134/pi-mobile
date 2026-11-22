# 逐套打印令牌值 vs 渲染图实测（找出真正的令牌偏移）
import io
import os
import re
import statistics

from PIL import Image

SPEC = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'
RENDERS = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'

s = io.open(SPEC, encoding='utf-8').read()
blocks = re.split(r'\n\s*PiThemeSpec\(', s)
themes = {}
for b in blocks[1:]:
    idm = re.search(r"id:\s*'([a-z0-9]+)'", b)
    if not idm:
        continue
    tid = idm.group(1)

    def col(key):
        m = re.search(r'\b%s:\s*(?:const\s+)?Color\(0x([0-9A-Fa-f]{8})\)' % key, b) or \
            re.search(r'\b%s:\s*0x([0-9A-Fa-f]{8})' % key, b)
        return m.group(1).upper() if m else None

    themes[tid] = {k: col(k) for k in ('canvas', 'pane', 'card', 'accent', 'accentStrong', 'accentSoft', 'codeBg')}


def med(img, cx, cy, r=4):
    px = img.convert('RGB').load()
    v = [px[x, y] for x in range(cx - r, cx + r + 1) for y in range(cy - r, cy + r + 1)
         if 0 <= x < img.width and 0 <= y < img.height]
    return tuple(int(statistics.median(c[i] for c in v)) for i in range(3))


def hx(c):
    return '#%02X%02X%02X' % c


def rgb(v):
    return None if not v else (int(v[2:4], 16), int(v[4:6], 16), int(v[6:8], 16))


def d(a, b):
    return -1 if (a is None or b is None) else max(abs(a[i] - b[i]) for i in range(3))


print('%-14s %-22s %-22s %-22s' % ('theme', 'card(令牌 vs 渲染)', 'accent|strong(令牌 vs 渲染)', 'canvas(令牌 vs 渲染)'))
for tid, tk in sorted(themes.items()):
    f = [x for x in os.listdir(RENDERS) if x.startswith(tid + '_tablet_wide_4pane')]
    if not f:
        continue
    img = Image.open(os.path.join(RENDERS, f[0])).convert('RGB')
    sx, sy = img.width / 1280.0, img.height / 854.0
    r_card = med(img, int(700 * sx), int(575 * sy))
    r_btn = med(img, int(1100 * sx), int(682 * sy))
    r_bg = med(img, int(200 * sx), int(780 * sy))
    tc, ta, ts, tbg = rgb(tk['card']), rgb(tk['accent']), rgb(tk['accentStrong']), rgb(tk['canvas'])
    flag = ''
    if d(tc, r_card) > 20:
        flag += ' [!card]'
    if min(d(ta, r_btn), d(ts, r_btn)) > 20:
        flag += ' [!btn]'
    print('%-14s %-9s/%-9s D%-3d  %-9s/%-9s D%-3d  %-9s/%-9s D%-3d%s' % (
        tid, hx(tc) if tc else '-', hx(r_card), d(tc, r_card),
        hx(ta) if ta else '-', hx(r_btn), min(d(ta, r_btn), d(ts, r_btn)),
        hx(tbg) if tbg else '-', hx(r_bg), d(tbg, r_bg), flag))
