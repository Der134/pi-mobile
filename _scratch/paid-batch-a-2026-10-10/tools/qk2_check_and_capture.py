# -*- coding: utf-8 -*-
"""QK2：EXTRA_INITIAL_URI（文档 URI primary:）生效性检查 + 进度取证一把跑完。
 首屏若直接看到 Download ⇒ 起点生效 ⇒ 继续：Download → 夹具 → 使用此文件夹 → 允许 → 轮询回 App 连拍。"""
import io
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\qk2.txt'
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


def tap_scroll(pred, tag, exact=False, tries=5):
    for i in range(tries):
        hit = tap_text(pred, '%s_%d' % (tag, i), exact)
        if hit:
            return hit
        pi.swipe(1600, 1700, 1600, 950, 300, 1.0)
        time.sleep(0.8)
    return None


L = []
L.append('=== QK2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
raw('am', 'force-stop', 'com.google.android.documentsui')
time.sleep(1.5)
raw('appops', 'set', '--uid', PKG, 'MANAGE_EXTERNAL_STORAGE', 'deny')
L.append('夹具数 = %s；appops=deny' % raw('ls', '/sdcard/Download/' + NAME, '|', 'wc', '-l').strip())

pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
tap_text('聊天', 'qk2_chat', exact=True)
time.sleep(1.2)
for nd, b in dn('qk2_ws'):
    if nd is not None and nd.get('clickable') == 'true' and '工作区' in b and '/storage' in b:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        break
time.sleep(2.2)
tap_text('免授权：导入系统目录', 'qk2_b', exact=True)
time.sleep(1.4)
L.append('开始导入 = %r' % (tap_text('开始导入', 'qk2_d', exact=True),))
time.sleep(5.0)
L.append('SAF = %s' % pi.focused())
first = texts('qk2_saf')
L.append('首屏 = %s' % (first[:12],))
L.append('★ 起点生效（首屏含 Download）= %s' % any(t.strip() == 'Download' for t in first))
L.append('Download = %r' % (tap_scroll('Download', 'qk2_dl'),))
time.sleep(1.8)
L.append('夹具 = %r' % (tap_scroll(NAME, 'qk2_fx'),))
time.sleep(1.8)
L.append('使用此文件夹 = %r' % (tap_text('使用此文件夹', 'qk2_use', exact=True),))
time.sleep(2.2)
L.append('允许 = %r' % (tap_text('允许', 'qk2_allow', exact=True),))

t0 = time.time()
back = False
while time.time() - t0 < 30:
    if 'pipocket' in pi.focused():
        back = True
        break
    time.sleep(0.3)
L.append('回到 App = %s（%.1fs）' % (back, time.time() - t0))
got = 0
for i in range(14):
    img = pi.shot('qk2_prog_%d' % i)
    hit = [r for r in texts('qk2_p%d' % i) if '已拷贝' in r or '正在导入' in r or '大目录' in r]
    if hit:
        got += 1
        L.append('   ★连拍#%d 进度=%s' % (i, hit[:2]))
    time.sleep(0.3)
if not got:
    L.append('   ⚠️ 未捕获进度行')
time.sleep(10.0)
copied = raw('ls', '/sdcard/Android/data/%s/files/imported/%s' % (PKG, NAME), '|', 'wc', '-l').strip()
L.append('导入文件数 = %s（期望 %d）；前台 = %s' % (copied, N, pi.focused()))
time.sleep(1.0)
for nd, b in dn('qk2_after'):
    if nd is not None and nd.get('clickable') == 'true' and '工作区' in b and '/storage' in b:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        break
time.sleep(2.4)
allnodes = texts('qk2_picker')
L.append('选择器含夹具名 = %s' % any(NAME in x for x in allnodes))
tap_text('取消', 'qk2_cancel', exact=True)
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2400])
