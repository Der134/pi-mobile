# -*- coding: utf-8 -*-
"""QJ1（进度取证·逐级进入版，最后一次尝试）：
 选择器可能停在**根列表**（首屏是设备名条目）⇒ 先点根条目（含 "Pad"/设备名 或 "内部存储"），
 再找 Download（可滚动），再找夹具，再「使用此文件夹」→「允许」；随后轮询回 App 连拍抓进度。"""
import io
import re
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\qj1.txt'
ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SER = '02888C1205441540'
PKG = 'com.pipocket.pipoc'
NAME = 'saf-progress-test'
N = 400


def raw(*a):
    return subprocess.run([ADB, '-s', SER, 'shell', *a], capture_output=True, timeout=600).stdout.decode('utf-8', 'replace')


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def texts(tag):
    return [b[:44] for nd, b in dn(tag) if nd is not None and b.strip()]


def tap_text(pred, tag, exact=False):
    for nd, b in dn(tag):
        if nd is None or not b.strip() or nd.get('clickable') != 'true':
            continue
        if (b.strip() == pred) if exact else (pred in b):
            pi.tap(nd['cx'], nd['cy'], 1.6)
            return b[:40]
    return None


def tap_with_scroll(pred, tag, exact=False, tries=5):
    for i in range(tries):
        hit = tap_text(pred, '%s_%d' % (tag, i), exact)
        if hit:
            return hit
        pi.swipe(1600, 1700, 1600, 950, 300, 1.0)
        time.sleep(0.8)
    return None


L = []
L.append('=== QJ1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
raw('am', 'force-stop', 'com.google.android.documentsui')
time.sleep(1.5)
raw('appops', 'set', '--uid', PKG, 'MANAGE_EXTERNAL_STORAGE', 'deny')
L.append('0) 选择器已清 + deny；夹具数 = %s' % raw('ls', '/sdcard/Download/' + NAME, '|', 'wc', '-l').strip())

pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
tap_text('聊天', 'qj1_chat', exact=True)
time.sleep(1.2)
for nd, b in dn('qj1_ws'):
    if nd is not None and nd.get('clickable') == 'true' and '工作区' in b and '/storage' in b:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        break
time.sleep(2.2)
L.append('1) 入口 = %r；开始导入 = %r' % (tap_text('免授权：导入系统目录', 'qj1_b', exact=True),
                                    (time.sleep(1.4), tap_text('开始导入', 'qj1_d', exact=True))[1]))
time.sleep(5.0)
L.append('2) SAF = %s' % pi.focused())
L.append('   首屏 = %s' % (texts('qj1_saf')[:8],))
# 逐级：根条目（设备名/内部存储）→ Download → 夹具
for cand in ('内部存储', 'Xiaomi', 'Pad', '存储'):
    got = tap_text(cand, 'qj1_root_%s' % cand)
    if got:
        L.append('3) 进入根条目 %r' % got)
        time.sleep(2.0)
        break
else:
    L.append('3) 未见根条目（可能已在内部存储）')
L.append('   Download = %r' % (tap_with_scroll('Download', 'qj1_dl'),))
time.sleep(1.8)
L.append('   夹具 = %r' % (tap_with_scroll(NAME, 'qj1_fx'),))
time.sleep(1.8)
L.append('4) 使用此文件夹 = %r' % (tap_text('使用此文件夹', 'qj1_use', exact=True),))
time.sleep(2.2)
L.append('   允许 = %r' % (tap_text('允许', 'qj1_allow', exact=True),))

t0 = time.time()
back = False
while time.time() - t0 < 30:
    if 'pipocket' in pi.focused():
        back = True
        break
    time.sleep(0.3)
L.append('5) 回到 App = %s（%.1fs）' % (back, time.time() - t0))
got = 0
for i in range(12):
    img = pi.shot('qj1_prog_%d' % i)
    hit = [r for r in texts('qj1_p%d' % i) if '已拷贝' in r or '正在导入' in r or '大目录' in r]
    if hit:
        got += 1
        L.append('   连拍#%d 进度=%s' % (i, hit[:2]))
    time.sleep(0.3)
if not got:
    L.append('   ⚠️ 未捕获进度行（仍按未取证处理）')
time.sleep(8.0)
copied = raw('ls', '/sdcard/Android/data/%s/files/imported/%s' % (PKG, NAME), '|', 'wc', '-l').strip()
L.append('6) 导入文件数 = %s（期望 %d）；前台 = %s' % (copied, N, pi.focused()))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2200])
