# -*- coding: utf-8 -*-
"""F-18/F-19 真机复验：抓 4pane（聊天页）+ 引擎页按钮区，并与稿并排 + 取色判定。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image, ImageDraw, ImageFont      # noqa: E402
import pi                                        # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-06-2026-10-08'
D = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\06-flat\r2'
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'


def rail_tap(label, wait=1.6):
    xml = pi.dump('rail_fix')
    for n in pi.clickables(xml):
        d = (n.get('content-desc') or '').strip()
        w, h = n['box'][2] - n['box'][0], n['box'][3] - n['box'][1]
        if w < 300 and h < 300 and d.startswith(label):
            pi.tap(n['cx'], n['cy'], wait)
            return True
    print('!! rail 未找到', label)
    return False


pi.awake_foreground()
pi.rotate('landscape')
rail_tap('聊天')
img = pi.shot('wide_4pane_fix.png', tag='06-flat/r2')
print('wide_4pane_fix %s nonwhite=%.4f' % (img.size, pi.nonwhite(img)))
rail_tap('引擎', 2.0)
for _ in range(4):
    pi.swipe(1600, 600, 1600, 1900, 220, 0.6)
img = pi.shot('wide_engine_fix.png', tag='06-flat/r2')
print('wide_engine_fix %s nonwhite=%.4f' % (img.size, pi.nonwhite(img)))

# ---- 并排：引擎页运行卡按钮 / 4pane 右栏按钮栈 ----
re_ = pi.render('flat_tablet_wide_engine.png')
r4 = pi.render('flat_tablet_wide_4pane.png')
eng = Image.open(os.path.join(D, 'wide_engine_fix.png')).convert('RGB')
pane = Image.open(os.path.join(D, 'wide_4pane_fix.png')).convert('RGB')
lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 16)


def pair(name, render, dev, rbox, off, zoom):
    x1, y1, x2, y2 = rbox
    rc = render.crop(rbox)
    dc = dev.crop((int(x1 * 2.5), int((y1 + off) * 2.5), int(x2 * 2.5), int((y2 + off) * 2.5))).resize(rc.size, Image.LANCZOS)
    sz = (int(rc.width * zoom), int(rc.height * zoom))
    rc, dc = rc.resize(sz, Image.LANCZOS), dc.resize(sz, Image.LANCZOS)
    sheet = Image.new('RGB', (sz[0] + 16, sz[1] * 2 + 48), (235, 235, 235))
    dr = ImageDraw.Draw(sheet)
    dr.text((6, 4), name + '  上=稿 下=真机 v1.1.60', font=lab, fill=(0, 0, 0))
    sheet.paste(rc, (8, 24))
    sheet.paste(dc, (8, 24 + sz[1] + 8))
    p = os.path.join(OUT, name + '.png')
    sheet.save(p)
    print('saved', p)


pair('M_engine_buttons_after', re_, eng, (940, 175, 1270, 232), 27, 2.2)
pair('N_pane_buttons_after', r4, pane, (950, 650, 1275, 845), 31, 1.5)
pair('O_logblock_after', re_, eng, (20, 520, 1270, 660), 27, 1.2)

# ---- 红色占比判定（真机 P3 下 errText #E53935 → #D3483E） ----
def reddish(img, box, thr=60):
    sub = img.crop(box)
    px = sub.load()
    n = tot = 0
    for x in range(0, sub.width, 2):
        for y in range(0, sub.height, 2):
            r, g, b = px[x, y][:3]
            tot += 1
            if r > 140 and r - g > thr and r - b > thr:
                n += 1
    return n / float(tot)


S = 2.5
print('\n真机 4pane 右栏按钮栈 红占比 = %.4f（应 >0：停止引擎为危险色）'
      % reddish(pane, (int(950 * S), int((650 + 31) * S), int(1275 * S), int((845 + 31) * S))))
print('真机 引擎页运行卡按钮区 红占比 = %.4f（应 ≈0：强制重启已中性）'
      % reddish(eng, (int(940 * S), int((175 + 27) * S), int(1270 * S), int((232 + 27) * S))))
print('稿   4pane 右栏按钮栈 红占比 = %.4f' % reddish(r4, (950, 650, 1275, 845)))
print('稿   引擎页运行卡按钮区 红占比 = %.4f' % reddish(re_, (940, 175, 1270, 232)))
