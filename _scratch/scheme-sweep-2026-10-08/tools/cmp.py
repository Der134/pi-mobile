# -*- coding: utf-8 -*-
"""比对：渲染图（1280×854 / 854×1280）↔ 真机截图（×2.5）。

产出（每套每视口）：
  cmp_<kind>_full.png   左=稿 右=真机（同尺寸并排）
  cmp_<kind>_pair.png   分区对：每区上=稿 下=真机（1:1，便于逐元素看）
  cmp_<kind>_metrics.txt 分区色差 + 非白比 + 最差区排行

用法：python cmp.py <NN> [kind]
"""
import io
import os
import sys

from PIL import Image, ImageChops, ImageDraw

import pi

KINDS = {
    'wide_4pane': ('tablet_wide_4pane', pi.LAND),
    'wide_engine': ('tablet_wide_engine', pi.LAND),
    'portrait': ('tablet_portrait', pi.PORT),
}

# 轮次目录（可选）：SWEEP_PHASE=r2 ⇒ 读/写 <NN>-<id>/r2/ 而不是 <NN>-<id>/
PHASE = os.environ.get('SWEEP_PHASE', '')


def devdir(n):
    d = pi.outdir(n)
    if PHASE:
        d = os.path.join(d, PHASE)
        os.makedirs(d, exist_ok=True)
    return d


def _logo_top(img, accent, xr=(0, 130), yr=(0, 260), tol=60):
    """在 rail 区域找**强调色填充的 π 标志**顶边（y，图像自身尺度）。"""
    px = img.load()
    x1, x2 = xr
    y1, y2 = yr
    for y in range(y1, y2):
        cnt = 0
        for x in range(x1, x2):
            c = px[x, y]
            if max(abs(c[i] - accent[i]) for i in range(3)) <= tol:
                cnt += 1
        if cnt >= 8:                       # 至少 8px 宽才认作标志填充（排除 1px 描边噪声）
            return y
    return None


def landmark_off(n, kind):
    """以 π 标志顶边为地标求偏移（渲染尺度 px）——比互相关稳（长列表会假对齐）。"""
    rid, _ = KINDS[kind]
    r = pi.render('%s_%s.png' % (pi.spec(n)['id'], rid))
    dpath = os.path.join(devdir(n), kind + '.png')
    if r is None or not os.path.exists(dpath):
        return None
    d = Image.open(dpath).convert('RGB')
    acc = pi.spec(n)['accent']
    rt = _logo_top(r, acc)
    dt = _logo_top(d, acc)
    if rt is None or dt is None:
        return None
    return int(round(dt / pi.SCALE)) - rt


def align_off(r, d, probe_x=(0, 130)):
    """求设备内容相对渲染图的**垂直偏移**（渲染尺度 px）。

    优先用地标（π 标志顶边）；地标不可得时退回 rail 列互相关。
    """
    W, H = r.size
    ds = d.resize((W, H), Image.LANCZOS)
    x1, x2 = probe_x
    best = None
    for off in range(0, 80):
        a = r.crop((x1, 0, x2, H - off))
        b = ds.crop((x1, off, x2, H))
        diff = ImageChops.difference(a, b).convert('L')
        h = diff.histogram()
        v = sum(h[20:]) / float(a.width * a.height)
        if best is None or v < best[0]:
            best = (v, off)
    return best[1]


def load_pair(n, kind, off=None):
    """返回（渲染图, 真机图）**内容对齐**后的同尺寸图；对齐后高度 = H - offset。"""
    rid, _ = KINDS[kind]
    r = pi.render('%s_%s.png' % (pi.spec(n)['id'], rid))
    dpath = os.path.join(devdir(n), kind + '.png')
    if r is None or not os.path.exists(dpath):
        return None, None, None
    d = Image.open(dpath).convert('RGB')
    if off is None:
        off = landmark_off(n, kind)
        if off is None or not (20 <= off <= 60):
            off = align_off(r, d)
    off_dev = int(round(off * pi.SCALE))
    W, H = r.size
    r2 = r.crop((0, 0, W, H - off))
    d2 = d.crop((0, off_dev, W * 5 // 2, d.size[1])).resize(r2.size, Image.LANCZOS)
    return r2, d2, off


def regions(W, H, cols, rows):
    out = []
    for j in range(rows):
        for i in range(cols):
            out.append((i * W // cols, j * H // rows, (i + 1) * W // cols, (j + 1) * H // rows))
    return out


def metrics(r, d, n, kind, cols=6, rows=4):
    W, H = r.size
    lines = ['# %02d %s %s  render=%s' % (n, pi.spec(n)['id'], kind, r.size)]
    rowsout = []
    for idx, box in enumerate(regions(W, H, cols, rows)):
        rc, dc = r.crop(box), d.crop(box)
        mr = pi.med(rc, rc.width // 2, rc.height // 2, min(rc.width, rc.height) // 6)
        md = pi.med(dc, dc.width // 2, dc.height // 2, min(dc.width, dc.height) // 6)
        nw_r, nw_d = pi.nonwhite(rc), pi.nonwhite(dc)
        rowsout.append((pi.dmax(mr, md), idx, box, pi.hexs(mr), pi.hexs(md), nw_r, nw_d))
    rowsout.sort(reverse=True)
    lines.append('%-6s %-22s %-9s %-9s %-7s %-7s' % ('Δ色', '区(盒)', '稿', '真机', '稿非白', '机非白'))
    for dd, idx, box, a, b, nr, nd in rowsout:
        lines.append('%-6s %-22s %-9s %-9s %-7.3f %-7.3f' % (dd, '#%d%s' % (idx, box), a, b, nr, nd))
    lines.append('整体非白：稿=%.4f 真机=%.4f' % (pi.nonwhite(r), pi.nonwhite(d)))
    txt = '\n'.join(lines)
    io.open(os.path.join(devdir(n), 'cmp_%s_metrics.txt' % kind), 'w', encoding='utf-8').write(txt)
    return txt, rowsout


def full(r, d, n, kind):
    W, H = r.size
    c = Image.new('RGB', (W * 2 + 24, H + 28), (250, 250, 250))
    dr = ImageDraw.Draw(c)
    dr.text((6, 8), 'RENDER %s' % kind, fill=(190, 0, 0))
    dr.text((W + 30, 8), 'DEVICE %02d %s' % (n, pi.spec(n)['id']), fill=(0, 0, 190))
    c.paste(r, (0, 26))
    c.paste(d, (W + 24, 26))
    p = os.path.join(devdir(n), 'cmp_%s_full.png' % kind)
    c.save(p)
    return p


def pair(r, d, n, kind, cols=3, rows=2, zoom=1.0):
    """分区对：每区左=稿 右=真机，便于逐元素核对。"""
    W, H = r.size
    regs = regions(W, H, cols, rows)
    cw = int(W / cols * zoom)
    ch = int(H / rows * zoom)
    c = Image.new('RGB', (cw * 2 * cols + 20 * (cols + 1), ch * rows + 20 * (rows + 1) + 20),
                  (245, 245, 245))
    dr = ImageDraw.Draw(c)
    dr.text((8, 6), 'PAIR %02d %s — 每区 左=RENDER 右=DEVICE' % (n, kind), fill=(0, 0, 0))
    for idx, box in enumerate(regs):
        i, j = idx % cols, idx // cols
        rc = r.crop(box).resize((cw, ch), Image.LANCZOS)
        dc = d.crop(box).resize((cw, ch), Image.LANCZOS)
        x = 20 + i * (cw * 2 + 20)
        y = 24 + j * (ch + 20)
        c.paste(rc, (x, y))
        c.paste(dc, (x + cw, y))
        dr.rectangle([x - 1, y - 1, x + cw - 1, y + ch - 1], outline=(200, 0, 0))
        dr.rectangle([x + cw, y - 1, x + 2 * cw - 1, y + ch - 1], outline=(0, 0, 200))
    p = os.path.join(devdir(n), 'cmp_%s_pair.png' % kind)
    c.save(p)
    return p


def run(n, kinds=None):
    out = []
    for kind in (kinds or list(KINDS)):
        r, d, off = load_pair(n, kind)
        if r is None:
            out.append('%s MISSING' % kind)
            continue
        txt, _ = metrics(r, d, n, kind)
        full(r, d, n, kind)
        pair(r, d, n, kind)
        out.append('%s align_off=%s %s -> ok' % (kind, off, r.size))
    print('\n'.join(out))


if __name__ == '__main__':
    n = int(sys.argv[1])
    k = [sys.argv[2]] if len(sys.argv) > 2 else None
    run(n, k)
