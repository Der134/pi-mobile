# -*- coding: utf-8 -*-
"""QD2（A8 残余 E2E·修正版）：
 夹具由**主机生成 + adb push**（300 个文件，确保拷贝耗时 > 数秒）；
 「允许」后**轮询前台**回 App 再连拍，抓进度弹窗；
 校验导入文件数、复开选择器找「最近」里的导入目录；最后现场恢复。"""
import io
import os
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\qd2.txt'
ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SER = '02888C1205441540'
HOST_FIX = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\saf-progress-test'
N = 300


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


def find_scroll(text, tag, tries=6):
    for i in range(tries):
        hit = tap_exact(text, tag + str(i))
        if hit is not None:
            return hit
        pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.9)
    return None


L = []
L.append('=== QD2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))

# ① 夹具（主机生成 + push）
os.makedirs(HOST_FIX, exist_ok=True)
for i in range(1, N + 1):
    p = os.path.join(HOST_FIX, 'f%03d.txt' % i)
    if not os.path.exists(p):
        io.open(p, 'w', encoding='utf-8').write('line-%d\n' % i)
raw('appops', 'set', '--uid', 'com.pipocket.pipoc', 'MANAGE_EXTERNAL_STORAGE', 'deny')
raw('rm', '-rf', '/sdcard/Download/saf-progress-test')
subprocess.run([ADB, '-s', SER, 'push', HOST_FIX, '/sdcard/Download/'], capture_output=True, timeout=600)
cnt = raw('sh', '-c', 'ls /sdcard/Download/saf-progress-test | wc -l').strip()
L.append('① 夹具文件数 = %s（期望 %d）；appops 已 deny' % (cnt, N))

pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
tap_exact('聊天', 'qd2_chat')
time.sleep(1.0)
for nd, b in dn('qd2_ws'):
    if nd is not None and nd.get('clickable') == 'true' and '工作区' in b and '/storage' in b:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        break
time.sleep(2.0)
L.append('② 导入入口 = %r' % (tap_exact('免授权：导入系统目录', 'qd2_banner'),))
time.sleep(1.4)
L.append('   开始导入 = %r' % (tap_exact('开始导入', 'qd2_dlg'),))
time.sleep(4.5)
L.append('   SAF = %s' % pi.focused())
L.append('③ Download = %r' % (find_scroll('Download', 'qd2_dl'),))
time.sleep(1.6)
L.append('   夹具目录 = %r' % (find_scroll('saf-progress-test', 'qd2_fx'),))
time.sleep(1.6)
L.append('   使用此文件夹 = %r' % (tap_exact('使用此文件夹', 'qd2_use'),))
time.sleep(1.8)
L.append('   允许 = %r' % (tap_exact('允许', 'qd2_allow'),))

# ④ 轮询前台回 App ⇒ 连拍抓进度
t0 = time.time()
back = False
while time.time() - t0 < 20:
    if 'pipocket' in pi.focused():
        back = True
        break
    time.sleep(0.4)
L.append('④ 回到 App = %s（等待 %.1fs）' % (back, time.time() - t0))
for i in range(6):
    img = pi.shot('qd2_prog_%d' % i)
    rows = [b[:44] for nd, b in dn('qd2_p%d' % i) if nd is not None and b.strip()]
    hit = [r for r in rows if '已拷贝' in r or '正在导入' in r or '大目录' in r]
    L.append('   连拍#%d 非白=%.4f 进度行=%s' % (i, pi.nonwhite(img), hit[:2]))
    time.sleep(0.6)

time.sleep(8.0)
copied = raw('sh', '-c', 'ls /sdcard/Android/data/com.pipocket.pipoc/files/imported/saf-progress-test 2>/dev/null | wc -l').strip()
L.append('⑤ 导入后前台 = %s；导入目录文件数 = %s（期望 %d）' % (pi.focused(), copied, N))

# ⑥ 「最近」是否含导入目录
time.sleep(1.0)
for nd, b in dn('qd2_after'):
    if nd is not None and nd.get('clickable') == 'true' and '工作区' in b and '/storage' in b:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        break
time.sleep(2.4)
allnodes = [b for nd, b in dn('qd2_picker') if nd is not None and b.strip()]
L.append('⑥ 选择器含「saf-progress-test」= %s' % any('saf-progress-test' in x for x in allnodes))
L.append('   前 12 节点 = %s' % ([x[:30] for x in allnodes[:12]],))
tap_exact('取消', 'qd2_cancel')
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2400])
