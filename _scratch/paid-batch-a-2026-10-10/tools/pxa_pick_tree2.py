# -*- coding: utf-8 -*-
"""PXA：SAF 选择器 —— 回根 → 进「下载」→ 进 saf-import-test → 使用此文件夹 → 允许。"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pxa.txt'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def crumb(tag):
    out = []
    for nd, b in dn(tag):
        if nd is not None and b and nd['box'][1] < 240 and nd['box'][0] < 1200:
            out.append(b[:40])
    return out


def tap_first(tag, pats, exact=False):
    for nd, b in dn(tag):
        if nd is None or nd.get('clickable') != 'true':
            continue
        for p in pats:
            if (b.strip() == p) if exact else (p in b):
                pi.tap(nd['cx'], nd['cy'], 2.0)
                return b[:36]
    return None


L = []
L.append('=== PXA %s 前台=%s' % (time.strftime('%H:%M:%S'), pi.focused()))

# 抽屉若开着：点内部存储根行（x<800, y 240..340）
L.append('① 抽屉/根：candidates=%s' % (crumb('pxa0'),))
hit = None
for nd, b in dn('pxa0'):
    if nd is not None and nd.get('clickable') == 'true' and b.strip() == 'Xiaomi Pad 7S Pro 12.5':
        pi.tap(nd['cx'], nd['cy'], 2.2)
        hit = list(nd['box'])
        break
L.append('   点内部存储根 = %r' % (hit,))
time.sleep(2.2)
L.append('   现在 crumb = %s' % (crumb('pxa1'),))

# 根目录里找「下载」/Download（滚动）
got = None
for i in range(6):
    got = tap_first('pxa_d%d' % i, ['下载', 'Download'], exact=True)
    if got:
        break
    pi.swipe(1600, 1800, 1600, 1000, 300, 1.0)
    time.sleep(1.1)
L.append('② 进入「下载」= %r；crumb=%s' % (got, crumb('pxa2')))
time.sleep(1.8)

# 找 saf-import-test
got2 = None
for i in range(6):
    got2 = tap_first('pxa_f%d' % i, ['saf-import-test'])
    if got2:
        break
    pi.swipe(1600, 1800, 1600, 1000, 300, 1.0)
    time.sleep(1.1)
L.append('③ 进入 saf-import-test = %r；crumb=%s' % (got2, crumb('pxa3')))
time.sleep(1.8)

# 使用此文件夹 → 允许
got3 = tap_first('pxa_use', ['使用此文件夹', 'USE THIS FOLDER'], exact=True)
L.append('④ 「使用此文件夹」= %r' % (got3,))
if got3:
    time.sleep(2.0)
    img = pi.shot('pxa_01_confirm')
    rows = [b[:30] for nd, b in dn('pxa_conf') if nd is not None and b]
    L.append('   确认弹窗：%s' % (rows[:10],))
    got4 = tap_first('pxa_allow', ['允许', 'ALLOW'], exact=True)
    L.append('   允许 = %r' % (got4,))
time.sleep(9.0)
L.append('⑤ 等后前台 = %s' % pi.focused())
img = pi.shot('pxa_02_after')
L.append('   截图 %s 非白=%.4f' % (img.size, pi.nonwhite(img)))
rows = [b[:50] for nd, b in dn('pxa_after') if nd is not None and b]
L.append('   当前页：%s' % (rows[:10],))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2200])
