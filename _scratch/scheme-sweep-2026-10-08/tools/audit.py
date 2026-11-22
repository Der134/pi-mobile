# -*- coding: utf-8 -*-
"""渲染图侧审计（不碰设备）。

  python tokens.py           逐套：spec 令牌在渲染图里是否真的出现（R4 证据）
  python sig.py [band]       把 18 套的「签名区」裁切拼成 3 张长图（便于逐套读稿）
      band=top    引擎页顶部带（y 0..110）
      band=pane   四栏引擎栏签名槽（x 960..1280, y 380..600）
      band=all    两者都出
"""
import io
import os
import sys
from collections import Counter

from PIL import Image, ImageDraw

import pi

KEYS = ('canvas', 'pane', 'paneAlt', 'card', 'cardAlt', 'input', 'soft',
        'text', 'text2', 'text3', 'accent', 'accentStrong', 'accentSoft',
        'ok', 'warn', 'error', 'border')


def hist(img, step=2):
    px = img.load()
    c = Counter()
    for x in range(0, img.width, step):
        for y in range(0, img.height, step):
            c[px[x, y]] += 1
    return c


def near(hist_c, want, tol=3):
    n = 0
    for col, cnt in hist_c.items():
        if max(abs(col[i] - want[i]) for i in range(3)) <= tol:
            n += cnt
    return n


def tokens_report(nums=None):
    lines = []
    tot = 0
    for n in (nums or pi.SWEEP):
        s = pi.spec(n)
        r = pi.render('%s_tablet_wide_engine.png' % s['id'])
        r4 = pi.render('%s_tablet_wide_4pane.png' % s['id'])
        if r is None or r4 is None:
            lines.append('%02d %s MISSING' % (n, s['id']))
            continue
        h = hist(r4)                     # 用四栏图（含 rail/pane/card 全部表面）
        h2 = hist(r)
        allpx = sum(h.values())
        miss = []
        row = []
        for k in KEYS:
            want = s.get(k)
            if want is None:
                continue
            c1, c2 = near(h, want), near(h2, want)
            pct = 100.0 * max(c1, c2) / allpx
            row.append('%s=%.2f%%' % (k, pct))
            if max(c1, c2) == 0:
                miss.append(k)
        lines.append('%02d %-14s %s' % (n, s['id'], ' '.join(row)))
        if miss:
            lines.append('    !! 渲染图中找不到：%s' % ','.join(miss))
            tot += len(miss)
        # 渲染图里最高频的 8 个颜色，逐个回查是否属于 spec
        top = h.most_common(8)
        known = []
        for col, cnt in top:
            hit = [k for k in KEYS if s.get(k) and pi.dmax(col, s[k]) <= 3]
            known.append('%s(%s)' % (pi.hexs(col), ','.join(hit) if hit else '**未登记**'))
        lines.append('    top: %s' % ' '.join(known))
    lines.append('缺失令牌合计 = %d' % tot)
    txt = '\n'.join(lines)
    io.open(os.path.join(pi.OUT, 'TOKEN-AUDIT.txt'), 'w', encoding='utf-8').write(txt)
    print(txt)


def sig_top(n):
    s = pi.spec(n)
    r = pi.render('%s_tablet_wide_engine.png' % s['id'])
    return r.crop((0, 0, 1280, 112)) if r else None


def sig_pane(n):
    s = pi.spec(n)
    r = pi.render('%s_tablet_wide_4pane.png' % s['id'])
    return r.crop((955, 370, 1280, 620)) if r else None


def strip(band='top', per=6):
    nums = list(pi.SWEEP)
    fn = sig_top if band == 'top' else sig_pane
    out = []
    for i in range(0, len(nums), per):
        grp = nums[i:i + per]
        tiles = [(n, fn(n)) for n in grp]
        tiles = [(n, t) for n, t in tiles if t]
        if not tiles:
            continue
        W = max(t.width for _, t in tiles) + 130
        H = sum(t.height + 8 for _, t in tiles) + 16
        c = Image.new('RGB', (W, H), (235, 235, 235))
        dr = ImageDraw.Draw(c)
        y = 8
        for n, t in tiles:
            dr.text((6, y + t.height // 2 - 6), '%02d %s' % (n, pi.spec(n)['id']), fill=(0, 0, 0))
            c.paste(t, (128, y))
            dr.line([0, y + t.height + 3, W, y + t.height + 3], fill=(180, 180, 180))
            y += t.height + 8
        p = os.path.join(pi.OUT, 'sig_%s_%d.png' % (band, i // per + 1))
        c.save(p)
        out.append(p)
    print('\n'.join(out))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'tokens'
    if cmd == 'tokens':
        tokens_report()
    else:
        strip(sys.argv[2] if len(sys.argv) > 2 else 'top')
