# -*- coding: utf-8 -*-
"""QM1（收尾取证）：长等待 + dump 驱动（文本优先，文本不可点则按其坐标点容器）
 根条目 → Download → 夹具 → 使用此文件夹 → 允许 → 回 App 连拍抓进度 → 校验拷贝数与「最近」。"""
import io
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\qm1.txt'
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


def labels(tag):
    return [b[:40] for nd, b in dn(tag) if nd is not None and b.strip()]


def tap_label(pred, tag, exact=False, allow_text_only=False):
    """优先点 clickable 的标签节点；否则点同名标签的坐标（容器处理点击）。"""
    rows = dn(tag)
    for nd, b in rows:
        if nd is None or not b.strip() or nd.get('clickable') != 'true':
            continue
        if (b.strip() == pred) if exact else (pred in b):
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return 'clickable:%s' % b[:30]
    if allow_text_only:
        for nd, b in rows:
            if nd is not None and b.strip() and ((b.strip() == pred) if exact else (pred in b)):
                pi.tap(nd['cx'], nd['cy'], 1.8)
                return 'coord:%s' % b[:30]
    return None


L = []
L.append('=== QM1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
raw('am', 'force-stop', 'com.google.android.documentsui')
time.sleep(1.5)
raw('appops', 'set', '--uid', PKG, 'MANAGE_EXTERNAL_STORAGE', 'deny')
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
tap_label('聊天', 'qm1_chat', exact=True, allow_text_only=True)
time.sleep(1.2)
for nd, b in dn('qm1_ws'):
    if nd is not None and nd.get('clickable') == 'true' and '工作区' in b and '/storage' in b:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        break
time.sleep(2.2)
tap_label('免授权：导入系统目录', 'qm1_b', exact=True, allow_text_only=True)
time.sleep(1.4)
tap_label('开始导入', 'qm1_d', exact=True, allow_text_only=True)
time.sleep(10.0)                       # ← 长等待：列表要加载
L.append('SAF = %s' % pi.focused())
L.append('首屏标签（前 14）= %s' % (labels('qm1_s0')[:14],))

# ① 点「显示根目录」把根列表调出来（实验中它让树变丰富）
if any(x.strip() == '显示根目录' for x in labels('qm1_s1')):
    L.append('① 显示根目录 = %r' % (tap_label('显示根目录', 'qm1_s2', exact=True),))
    time.sleep(2.5)
# ② 进入内部存储（根条目）
L.append('② 内部存储 = %r' % (tap_label('Xiaomi Pad', 'qm1_s3', allow_text_only=True),))
time.sleep(3.5)
L.append('   进入后标签（前 14）= %s' % (labels('qm1_s4')[:14],))
# ③ Download
hit = tap_label('Download', 'qm1_s5', exact=True, allow_text_only=True)
L.append('③ Download = %r' % (hit,))
time.sleep(3.0)
L.append('   进入后标签（前 12）= %s' % (labels('qm1_s6')[:12],))
# ④ 夹具
L.append('④ 夹具 = %r' % (tap_label(NAME, 'qm1_s7', exact=True, allow_text_only=True),))
time.sleep(3.0)
L.append('⑤ 使用此文件夹 = %r' % (tap_label('使用此文件夹', 'qm1_s8', exact=True),))
time.sleep(3.0)
L.append('   允许 = %r' % (tap_label('允许', 'qm1_s9', exact=True),))

t0 = time.time()
back = False
while time.time() - t0 < 30:
    if 'pipocket' in pi.focused():
        back = True
        break
    time.sleep(0.3)
L.append('⑥ 回到 App = %s（%.1fs）' % (back, time.time() - t0))
got = 0
for i in range(16):
    img = pi.shot('qm1_prog_%d' % i)
    hit2 = [r for r in labels('qm1_p%d' % i) if '已拷贝' in r or '正在导入' in r or '大目录' in r]
    if hit2:
        got += 1
        L.append('   ★连拍#%d 进度=%s' % (i, hit2[:2]))
    time.sleep(0.25)
if not got:
    L.append('   ⚠️ 未捕获进度行')
time.sleep(10.0)
copied = raw('ls', '/sdcard/Android/data/%s/files/imported/%s' % (PKG, NAME), '|', 'wc', '-l').strip()
L.append('⑦ 导入文件数 = %s（期望 %d）；前台 = %s' % (copied, N, pi.focused()))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2600])
