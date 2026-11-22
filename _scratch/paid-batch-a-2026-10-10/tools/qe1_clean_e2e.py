# -*- coding: utf-8 -*-
"""QE1（干净版 A8 进度 E2E）：
 前置：App 停在目录浏览器 ⇒ 先「在当前目录新开会话」回到默认工作区；
 夹具：主机生成 60 个文件 push 到 /sdcard/Download/saf-progress-test（60>25 ⇒ 必有一次进度回推）；
 流程：工作区卡 → 免授权导入 → 开始导入 → SAF → Download → 夹具 → 使用此文件夹 → 允许
       → 轮询前台回 App → 0.4s 间隔连拍 6 张抓「正在导入…/已拷贝 N 个文件」→ 校验拷贝数 → 收尾。
"""
import io
import os
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\qe1.txt'
ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SER = '02888C1205441540'
PKG = 'com.pipocket.pipoc'
HOST = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\saf-fix60'
N = 60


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
        if pi.shot_size() == (2136, 3200):
            pi.swipe(1070, 2500, 1070, 1500, 300, 1.0)
        else:
            pi.swipe(1600, 1700, 1600, 900, 300, 1.0)
        time.sleep(0.9)
    return None


L = []
L.append('=== QE1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))

# 前置：若在浏览器页，回默认工作区
if tap_exact('在当前目录新开会话', 'qe1_enter') is not None:
    time.sleep(4.0)
    L.append('前置：已在浏览器页 ⇒ 点「在当前目录新开会话」（回默认工作区）')
else:
    L.append('前置：不在浏览器页')
time.sleep(1.0)

# 夹具
os.makedirs(HOST, exist_ok=True)
for i in range(1, N + 1):
    p = os.path.join(HOST, 'g%02d.txt' % i)
    if not os.path.exists(p):
        io.open(p, 'w', encoding='utf-8').write('line-%d\n' % i)
raw('appops', 'set', '--uid', PKG, 'MANAGE_EXTERNAL_STORAGE', 'deny')
raw('rm', '-rf', '/sdcard/Download/saf-progress-test')
subprocess.run([ADB, '-s', SER, 'push', HOST, '/sdcard/Download/'], capture_output=True, timeout=300)
raw('sh', '-c', 'mv /sdcard/Download/saf-fix60 /sdcard/Download/saf-progress-test')
cnt = raw('sh', '-c', 'ls /sdcard/Download/saf-progress-test | wc -l').strip()
L.append('夹具文件数 = %s（期望 %d）；appops=deny' % (cnt, N))

pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
tap_exact('聊天', 'qe1_chat')
time.sleep(1.2)
for nd, b in dn('qe1_ws'):
    if nd is not None and nd.get('clickable') == 'true' and '工作区' in b and '/storage' in b:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        break
time.sleep(2.2)
L.append('导入入口 = %r' % (tap_exact('免授权：导入系统目录', 'qe1_banner'),))
time.sleep(1.4)
L.append('开始导入 = %r' % (tap_exact('开始导入', 'qe1_dlg'),))
time.sleep(4.5)
L.append('SAF = %s' % pi.focused())
L.append('Download = %r' % (find_scroll('Download', 'qe1_dl'),))
time.sleep(1.6)
L.append('夹具 = %r' % (find_scroll('saf-progress-test', 'qe1_fx'),))
time.sleep(1.6)
L.append('使用此文件夹 = %r' % (tap_exact('使用此文件夹', 'qe1_use'),))
time.sleep(2.0)
L.append('允许 = %r' % (tap_exact('允许', 'qe1_allow'),))

t0 = time.time()
back = False
while time.time() - t0 < 25:
    if 'pipocket' in pi.focused():
        back = True
        break
    time.sleep(0.35)
L.append('回到 App = %s（%.1fs）' % (back, time.time() - t0))
for i in range(8):
    img = pi.shot('qe1_prog_%d' % i)
    rows = [b[:46] for nd, b in dn('qe1_p%d' % i) if nd is not None and b.strip()]
    hit = [r for r in rows if '已拷贝' in r or '正在导入' in r or '大目录' in r]
    if hit:
        L.append('   连拍#%d 进度行=%s' % (i, hit[:2]))
    time.sleep(0.4)
time.sleep(6.0)
copied = raw('sh', '-c', 'ls /sdcard/Android/data/com.pipocket.pipoc/files/imported/saf-progress-test 2>/dev/null | wc -l').strip()
L.append('导入目录文件数 = %s（期望 %d）' % (copied, N))
L.append('导入后前台 = %s' % pi.focused())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2200])
