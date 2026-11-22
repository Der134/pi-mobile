# -*- coding: utf-8 -*-
"""QL1（最后一次）：按**坐标**点根条目行（容器无文本），随后 Download → 夹具 → 使用此文件夹 → 允许，
成功后轮询回 App 连拍抓进度；失败即收手（如实记录「未取证」）。"""
import io
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\ql1.txt'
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


L = []
L.append('=== QL1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
raw('am', 'force-stop', 'com.google.android.documentsui')
time.sleep(1.5)
raw('appops', 'set', '--uid', PKG, 'MANAGE_EXTERNAL_STORAGE', 'deny')
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
tap_text('聊天', 'ql1_chat', exact=True)
time.sleep(1.2)
for nd, b in dn('ql1_ws'):
    if nd is not None and nd.get('clickable') == 'true' and '工作区' in b and '/storage' in b:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        break
time.sleep(2.2)
tap_text('免授权：导入系统目录', 'ql1_b', exact=True)
time.sleep(1.4)
tap_text('开始导入', 'ql1_d', exact=True)
time.sleep(5.0)
L.append('SAF = %s' % pi.focused())

rows = dn('ql1_saf')
L.append('选择器节点（box/clickable/文本）：')
for nd, b in rows[:16]:
    if nd is not None:
        L.append('   %-38s clickable=%-5s %s' % (str(list(nd['box'])), nd.get('clickable'), b[:38]))

# ① 按坐标点「…上的文件」行（容器可能 clickable=false，但点击仍由父级处理）
target = None
for nd, b in rows:
    if nd is not None and '上的文件' in b:
        target = nd
        break
if target is not None:
    pi.tap(target['cx'], target['cy'], 2.2)
    L.append('① 坐标点根条目行 center=(%d,%d) ⇒ 后续首屏 = %s' % (target['cx'], target['cy'], texts('ql1_after_root')[:8]))
else:
    L.append('① 未找到「…上的文件」节点')
time.sleep(1.0)
# ② Download → 夹具 → 使用此文件夹 → 允许
hit = tap_text('Download', 'ql1_dl', exact=True)
if hit is None:
    for i in range(3):
        pi.swipe(1600, 1700, 1600, 950, 300, 1.0)
        time.sleep(0.8)
        hit = tap_text('Download', 'ql1_dl%d' % i, exact=True)
        if hit:
            break
L.append('② Download = %r' % (hit,))
time.sleep(1.8)
fx = tap_text(NAME, 'ql1_fx', exact=True)
L.append('   夹具 = %r' % (fx,))
time.sleep(1.8)
L.append('   使用此文件夹 = %r' % (tap_text('使用此文件夹', 'ql1_use', exact=True),))
time.sleep(2.2)
L.append('   允许 = %r' % (tap_text('允许', 'ql1_allow', exact=True),))

t0 = time.time()
back = False
while time.time() - t0 < 30:
    if 'pipocket' in pi.focused():
        back = True
        break
    time.sleep(0.3)
L.append('③ 回到 App = %s（%.1fs）' % (back, time.time() - t0))
got = 0
for i in range(14):
    img = pi.shot('ql1_prog_%d' % i)
    hit2 = [r for r in texts('ql1_p%d' % i) if '已拷贝' in r or '正在导入' in r or '大目录' in r]
    if hit2:
        got += 1
        L.append('   ★连拍#%d 进度=%s' % (i, hit2[:2]))
    time.sleep(0.3)
if not got:
    L.append('   ⚠️ 未捕获进度行 ⇒ 按「未取证」记录')
time.sleep(10.0)
copied = raw('ls', '/sdcard/Android/data/%s/files/imported/%s' % (PKG, NAME), '|', 'wc', '-l').strip()
L.append('④ 导入文件数 = %s（期望 %d）' % (copied, N))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2400])
