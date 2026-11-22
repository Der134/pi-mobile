# -*- coding: utf-8 -*-
"""PX9：在 SAF 选择器里选 Download/saf-import-test → 「使用此文件夹」→ 允许 → 等拷贝完成。"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\px9.txt'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump 失败 %s)' % e)]


def find_tagged(tag, pats, exact=False):
    for nd, b in dn(tag):
        if nd is None:
            continue
        for p in pats:
            if (b.strip() == p) if exact else (p in b):
                return nd, b[:40]
    return None, None


L = []
L.append('=== PX9 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
L.append('前台 = %s' % pi.focused())

# ① 打开抽屉 → 内部存储
nd, b = find_tagged('px9_root', ['显示根目录'])
L.append('① 显示根目录按钮 = %r' % (b,))
if nd:
    pi.tap(nd['cx'], nd['cy'], 1.8)
    time.sleep(1.5)
    img = pi.shot('px9_01_drawer')
    rows = [x[:46] for x in [bb for _, bb in dn('px9_drawer')] if x]
    L.append('   抽屉条目：%s' % (rows[:12],))
    nd2, b2 = find_tagged('px9_drawer2', ['Xiaomi Pad 7S Pro'])
    L.append('   点内部存储 = %r' % (b2,))
    if nd2:
        pi.tap(nd2['cx'], nd2['cy'], 2.0)
        time.sleep(2.0)

# ② 找「下载」/Download（必要时滚动）
target = None
for i in range(5):
    nd, b = find_tagged('px9_l%d' % i, ['下载', 'Download'], exact=True)
    if nd:
        target = b
        pi.tap(nd['cx'], nd['cy'], 2.2)
        break
    pi.swipe(1600, 1900, 1600, 1100, 300, 1.0)
    time.sleep(1.2)
L.append('② 进入「下载」= %r' % (target,))
time.sleep(1.5)

# ③ 找 saf-import-test
target2 = None
for i in range(5):
    nd, b = find_tagged('px9_f%d' % i, ['saf-import-test'])
    if nd:
        target2 = b
        pi.tap(nd['cx'], nd['cy'], 2.2)
        break
    pi.swipe(1600, 1900, 1600, 1100, 300, 1.0)
    time.sleep(1.2)
L.append('③ 进入 saf-import-test = %r' % (target2,))
time.sleep(1.8)

# ④ 使用此文件夹
nd, b = find_tagged('px9_use', ['使用此文件夹', 'USE THIS FOLDER'])
L.append('④ 「使用此文件夹」= %r' % (b,))
if nd:
    pi.tap(nd['cx'], nd['cy'], 2.0)
    time.sleep(1.8)
    img = pi.shot('px9_02_confirm')
    rows = [x[:40] for x in [bb for _, bb in dn('px9_conf')] if x]
    L.append('   二次确认弹窗：%s' % (rows[:8],))
    nd2, b2 = find_tagged('px9_allow', ['允许', 'ALLOW'])
    L.append('   点允许 = %r' % (b2,))
    if nd2:
        pi.tap(nd2['cx'], nd2['cy'], 2.0)

# ⑤ 等拷贝 + 看回到哪里
time.sleep(8.0)
L.append('⑤ 等后前台 = %s' % pi.focused())
img = pi.shot('px9_03_after')
L.append('   截图 %s 非白=%.4f' % (img.size, pi.nonwhite(img)))
rows = [x[:56] for x in [bb for _, bb in dn('px9_after')] if x]
L.append('   当前页前 12 节点：%s' % (rows[:12],))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2400])
