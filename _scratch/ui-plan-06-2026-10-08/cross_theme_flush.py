# -*- coding: utf-8 -*-
"""「贴紧右框」跨主题复验：切到另一套主题 → 抓 4pane → 量间距（证明修复与主题无关）。"""
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image      # noqa: E402
import pi                  # noqa: E402
import pick                # noqa: E402

S, OFF = 2.5, 31
TARGETS = [int(a) for a in sys.argv[1:]] or [21]


def rail_tap(label, wait=1.8):
    xml = pi.dump('cross_rail')
    for n in pi.clickables(xml):
        d = (n.get('content-desc') or '').strip()
        w, h = n['box'][2] - n['box'][0], n['box'][3] - n['box'][1]
        if w < 300 and h < 300 and d.startswith(label):
            pi.tap(n['cx'], n['cy'], wait)
            return True
    return False


def go_settings():
    pi.awake_foreground()
    return rail_tap('设置', 1.8)


def select(n, retries=2):
    for _ in range(retries + 1):
        go_settings()
        xml = pi.dump('cross_settings')
        nav = pick.find(xml, '外观', region=(0, 300, 900, 2136))
        if not nav:
            continue
        pi.tap(nav[0]['cx'], nav[0]['cy'], 1.6)
        xml2 = pi.dump('cross_appearance')
        btn = pick.find(xml2, '选择主题')
        if not btn:
            continue
        pi.tap(btn[0]['cx'], btn[0]['cy'], 2.0)
        xml3 = pi.dump('cross_sheet')
        tgt = [c for c in pick.card_nodes(xml3) if c['num'] == n]
        for _ in range(4):
            if tgt:
                break
            pick.scroll_list(up=True, times=1)
            xml3 = pi.dump('cross_sheet_s')
            tgt = [c for c in pick.card_nodes(xml3) if c['num'] == n]
        if not tgt:
            pick.close_sheet()
            continue
        pi.tap(tgt[0]['cx'], tgt[0]['cy'], 1.5)
        pick.close_sheet(pi.dump('cross_after'))
        ok, how, _ = pick.verify(n)
        print('select %02d -> %s (%s)' % (n, ok, how))
        if ok:
            return True
    return False


def measure(tag, path, spec_n):
    sp = pi.spec(spec_n)
    im = Image.open(path).convert('RGB')
    px = im.load()
    W, H = im.size
    ya, yb = min(int((160 + OFF) * S), H - 2), min(int((1100 + OFF) * S), H - 1)
    y0, y1 = min(int((46 + OFF) * S), H - 2), min(int((80 + OFF) * S), H - 1)
    # 分隔线：x 900..1100dp 列里近 border 色最多者
    best = (0, None)
    for x in range(int(900 * S), min(int(1100 * S), W - 1)):
        cnt = sum(1 for y in range(ya, yb, 3)
                  if max(abs(px[x, y][i] - sp['border'][i]) for i in range(3)) <= 10)
        if cnt > best[0]:
            best = (cnt, x)
    x_div = best[1]
    cols = []
    for x in range(int(350 * S), x_div):
        cols.append(any(max(abs(px[x, y][i] - sp['accentSoft'][i]) for i in range(3)) <= 12
                        for y in range(y0, y1)))
    runs, s = [], None
    for i, h in enumerate(cols):
        if h and s is None:
            s = i
        elif not h and s is not None:
            if i - s > int(8 * S):
                runs.append((int(350 * S) + s, int(350 * S) + i - 1))
            s = None
    b = runs[-1][1] if runs else None
    print('%s: 分隔线 %.1fdp  胶囊组右缘 %s  间距 %.1fdp'
          % (tag, x_div / S, '—' if b is None else '%.1fdp' % (b / S),
             -1 if b is None else x_div / S - b / S))


for n in TARGETS:
    if not select(n):
        print('!! 主题 %02d 切换失败' % n)
        continue
    pi.rotate('landscape')
    rail_tap('聊天')
    xml = pi.dump('cross_sessions')
    cands = [x for x in pi.clickables(xml)
             if 30 <= x['cx'] <= 700 and 350 <= x['cy'] <= 2000 and (x['box'][2] - x['box'][0]) > 300]
    if cands:
        pi.tap(cands[0]['cx'], cands[0]['cy'], 4.0)
    p = pi.shot('cross_%02d.png' % n, tag='06-flat/r4')
    measure('主题 %02d %s' % (n, pi.spec(n)['id']), os.path.join(
        r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\06-flat\r4', 'cross_%02d.png' % n), n)
