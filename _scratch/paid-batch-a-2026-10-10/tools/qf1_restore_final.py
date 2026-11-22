# -*- coding: utf-8 -*-
"""QF1：彻底恢复 + 终态校验（v1.2.32）：
 ① force-stop 选择器；② appops allow；③ 浏览器页→「在当前目录新开会话」（确保工作区=默认）；
 ④ 删测试目录/夹具；⑤ 校验版本/引擎/会话数/主题/旋转。"""
import io
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\qf1.txt'
ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SER = '02888C1205441540'
PKG = 'com.pipocket.pipoc'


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
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return list(nd['box'])
    return None


L = []
L.append('=== QF1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
raw('am', 'force-stop', 'com.google.android.documentsui')
time.sleep(2.5)
raw('appops', 'set', '--uid', PKG, 'MANAGE_EXTERNAL_STORAGE', 'allow')
L.append('① appops = %s；前台 = %s' % (raw('appops', 'get', PKG, 'MANAGE_EXTERNAL_STORAGE').strip().split('\r\n')[0],
                                   pi.focused()))

pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
# 若仍在浏览器页：回默认工作区
if any(b.strip() == '在当前目录新开会话' for nd, b in dn('qf1_a')):
    L.append('② 在浏览器页 ⇒ 点「在当前目录新开会话」= %r' % (tap_exact('在当前目录新开会话', 'qf1_b'),))
    time.sleep(4.5)
else:
    L.append('② 不在浏览器页')

# 删测试物
raw('rm', '-rf', '/sdcard/Android/data/com.pipocket.pipoc/files/imported',
    '/sdcard/Download/saf-progress-test', '/sdcard/Download/saf-import-test', '/sdcard/Download/saf-fix60')
L.append('③ 残留 imported = %r / Download 测试夹具 = %r' % (
    raw('ls', '/sdcard/Android/data/com.pipocket.pipoc/files/imported').strip(),
    raw('sh', '-c', 'ls -d /sdcard/Download/saf-* 2>/dev/null').strip()))

# 校验
L.append('④ 版本 = %s' % raw('dumpsys', 'package', PKG).split('versionName=')[1].split('\n')[0].strip())
pi.tap(95, 310, 1.8)
L.append('   引擎 = %s' % ([b[:38] for nd, b in dn('qf1_eng') if '运行中' in b or '已停止' in b][:1],))
pi.tap(95, 463, 1.6)
cards = [b[:38] for nd, b in dn('qf1_cards') if nd is not None and nd.get('clickable') == 'true' and '·' in b]
L.append('   会话 %d 条：%s' % (len(cards), cards[:3]))
pi.tap(95, 772, 1.6)
for nd, b in dn('qf1_nav'):
    if b.startswith('外观') and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.6)
        break
time.sleep(1.0)
L.append('   主题 = %s' % ([b[:38] for nd, b in dn('qf1_app') if '当前' in b][:1],))
pi.rotate('landscape')
pi.restore_rotation()
L.append('   accel=%s' % raw('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:1600])
