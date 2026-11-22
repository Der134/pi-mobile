# -*- coding: utf-8 -*-
"""QD1（A8 残余 E2E）：① 撤销 all-files 造未授权态；② 造 300 文件夹具；③ 走导入流程，
在「允许」后**连续截图**抓进度弹窗文案；④ 校验拷贝数；⑤ 复开选择器看「最近」是否含导入目录；⑥ 现场恢复。"""
import io
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402
import tp  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\qd1.txt'
ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SER = '02888C1205441540'
DOCS = 'com.google.android.documentsui'
N_FILES = 300


def raw(*a):
    return subprocess.run([ADB, '-s', SER, 'shell', *a], capture_output=True, timeout=300).stdout.decode('utf-8', 'replace')


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def tap_exact(text, tag):
    for nd, b in dn(tag):
        if nd is not None and b.strip() == text and nd.get('clickable') == 'true':
            pi.tap(nd['cx'], nd['cy'], 1.6)
            return list(nd['box'])
    return None


L = []
L.append('=== QD1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))

# ① 未授权态 + 夹具
raw('appops', 'set', '--uid', 'com.pipocket.pipoc', 'MANAGE_EXTERNAL_STORAGE', 'deny')
raw('rm', '-rf', '/sdcard/Download/saf-progress-test')
raw('mkdir', '-p', '/sdcard/Download/saf-progress-test')
raw('sh', '-c', 'for i in $(seq 1 %d); do echo "line-$i" > /sdcard/Download/saf-progress-test/f$i.txt; done' % N_FILES)
cnt = raw('sh', '-c', 'ls /sdcard/Download/saf-progress-test | wc -l').strip()
L.append('① appops=%s；夹具文件数=%s' % (
    raw('appops', 'get', 'com.pipocket.pipoc', 'MANAGE_EXTERNAL_STORAGE').strip().split(';')[0], cnt))

pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
# 打开导入入口
tap_exact('聊天', 'qd1_chat')
time.sleep(1.0)
for nd, b in dn('qd1_ws'):
    if nd is not None and nd.get('clickable') == 'true' and '工作区' in b and '/storage' in b:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        break
time.sleep(2.0)
L.append('② 导入入口 = %r' % (tap_exact('免授权：导入系统目录', 'qd1_banner'),))
time.sleep(1.5)
L.append('   开始导入 = %r' % (tap_exact('开始导入', 'qd1_dlg'),))
time.sleep(4.5)
L.append('   SAF 前台 = %s' % pi.focused())

# ③ 选 Download → saf-progress-test → 使用此文件夹 → 允许
def find_scroll(text, tag, tries=6):
    for i in range(tries):
        hit = tap_exact(text, tag + str(i))
        if hit is not None:
            return hit
        pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.9)
    return None


L.append('③ 进入 Download = %r' % (find_scroll('Download', 'qd1_dl'),))
time.sleep(1.8)
L.append('   进入夹具 = %r' % (find_scroll('saf-progress-test', 'qd1_fx'),))
time.sleep(1.8)
L.append('   使用此文件夹 = %r' % (tap_exact('使用此文件夹', 'qd1_use'),))
time.sleep(2.0)
L.append('   允许 = %r' % (tap_exact('允许', 'qd1_allow'),))

# ④ 「允许」后立即连拍，抓进度弹窗文案
shots = []
for i in range(8):
    img = pi.shot('qd1_prog_%d' % i)
    rows = [b[:40] for nd, b in dn('qd1_p%d' % i) if nd is not None and b.strip()]
    hit = [r for r in rows if '已拷贝' in r or '正在导入' in r]
    shots.append((i, img.size, pi.nonwhite(img), hit[:2]))
    time.sleep(0.5)
for i, size, nw, hit in shots:
    L.append('④ 连拍#%d %s 非白=%.4f 进度行=%s' % (i, size, nw, hit))

time.sleep(6.0)
L.append('⑤ 导入后前台 = %s' % pi.focused())
copied = raw('sh', '-c', 'ls /sdcard/Android/data/com.pipocket.pipoc/files/imported/saf-progress-test 2>/dev/null | wc -l').strip()
L.append('   导入目录文件数 = %s（期望 %d）' % (copied, N_FILES))

# ⑥ 「最近」是否含导入目录：重开选择器看 chip
time.sleep(1.0)
for nd, b in dn('qd1_after'):
    if nd is not None and nd.get('clickable') == 'true' and '工作区' in b and '/storage' in b:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        break
time.sleep(2.2)
recent = [b[:32] for nd, b in dn('qd1_picker') if nd is not None and b.strip() and '最近' not in b][:10]
L.append('⑥ 选择器节点（前 10）= %s' % (recent,))
L.append('   含导入目录名 = %s' % any('saf-progress-test' in r for r in recent))
tap_exact('取消', 'qd1_cancel')
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2400])
