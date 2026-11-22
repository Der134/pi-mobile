# -*- coding: utf-8 -*-
"""PXB：① 取消负例（force-stop 选择器 ⇒ App 应提示「已取消导入」，且不建目录）
② 正例：根视图滚动找「下载」→ saf-import-test → 使用此文件夹 → 允许。"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pxb.txt'
DOCS = 'com.google.android.documentsui'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def tap_text(tag, pats, exact=True, need_clickable=False):
    for nd, b in dn(tag):
        if nd is None:
            continue
        if need_clickable and nd.get('clickable') != 'true':
            continue
        for p in pats:
            if (b.strip() == p) if exact else (p in b):
                pi.tap(nd['cx'], nd['cy'], 2.0)
                return (list(nd['box']), b[:34])
    return None


L = []
L.append('=== PXB %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))

# ① 取消负例
pi.sh('am', 'force-stop', DOCS)
time.sleep(3.0)
L.append('① force-stop 选择器后前台 = %s' % pi.focused())
time.sleep(2.0)
rows = [b[:50] for nd, b in dn('pxb_cancel') if nd is not None and b]
L.append('   App 侧提示行 = %s' % ([r for r in rows if '取消' in r or '导入' in r][:3],))
img = pi.shot('pxb_01_cancel')
L.append('   截图 %s 非白=%.4f' % (img.size, pi.nonwhite(img)))

# ② 正例：重开流程
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
pi.tap(95, 616, 2.0)
time.sleep(1.4)
hit = None
for nd, b in dn('pxb_chat'):
    if nd is not None and nd.get('clickable') == 'true' and '工作区' in b and '/storage' in b:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        hit = list(nd['box'])
        break
L.append('② 工作区卡 = %r' % (hit,))
time.sleep(2.2)
L.append('   导入入口 = %r' % (tap_text('pxb_pick', ['免授权：导入系统目录'], exact=False),))
time.sleep(1.6)
L.append('   开始导入 = %r' % (tap_text('pxb_dlg', ['开始导入']),))
time.sleep(5.0)
L.append('   SAF 前台 = %s' % pi.focused())

# 在根视图滚动找「下载」
got = None
for i in range(8):
    got = tap_text('pxb_root%d' % i, ['下载', 'Download'])
    if got:
        break
    pi.swipe(1600, 1800, 1600, 1000, 300, 1.0)
    time.sleep(1.1)
L.append('   进入「下载」= %r' % (got,))
time.sleep(2.0)

got2 = None
for i in range(6):
    got2 = tap_text('pxb_dl%d' % i, ['saf-import-test'], exact=False)
    if got2:
        break
    pi.swipe(1600, 1800, 1600, 1000, 300, 1.0)
    time.sleep(1.1)
L.append('   进入 saf-import-test = %r' % (got2,))
time.sleep(2.0)

got3 = tap_text('pxb_use', ['使用此文件夹', 'USE THIS FOLDER'])
L.append('   使用此文件夹 = %r' % (got3,))
if got3:
    time.sleep(2.2)
    img = pi.shot('pxb_02_confirm')
    rows = [b[:28] for nd, b in dn('pxb_conf') if nd is not None and b]
    L.append('   确认弹窗 = %s' % (rows[:10],))
    got4 = tap_text('pxb_allow', ['允许', 'ALLOW', '确定'])
    L.append('   允许 = %r' % (got4,))
time.sleep(10.0)
L.append('③ 等后前台 = %s' % pi.focused())
img = pi.shot('pxb_03_after')
L.append('   截图 %s 非白=%.4f' % (img.size, pi.nonwhite(img)))
rows = [b[:60] for nd, b in dn('pxb_after') if nd is not None and b]
L.append('   当前页前 12 = %s' % (rows[:12],))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2400])
