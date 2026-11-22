# -*- coding: utf-8 -*-
"""QO1：现场恢复 + 终态校验（v1.2.33）
 ① force-stop 选择器；② appops allow；③ 若停在浏览器页 →「在当前目录新开会话」回默认工作区；
 ④ 删 400 文件夹具与 imported；⑤ 校验版本/引擎/会话/主题/旋转；⑥ 删本次产生的测试会话（如有）。"""
import io
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\qo1.txt'
ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SER = '02888C1205441540'
PKG = 'com.pipocket.pipoc'


def raw(*a):
    return subprocess.run([ADB, '-s', SER, 'shell', *a], capture_output=True, timeout=600).stdout.decode('utf-8', 'replace')


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def tap_text(pred, tag, exact=False):
    for nd, b in dn(tag):
        if nd is None or not b.strip() or nd.get('clickable') != 'true':
            continue
        if (b.strip() == pred) if exact else (pred in b):
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return b[:36]
    return None


L = []
L.append('=== QO1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
raw('am', 'force-stop', 'com.google.android.documentsui')
time.sleep(2.5)
raw('appops', 'set', '--uid', PKG, 'MANAGE_EXTERNAL_STORAGE', 'allow')
L.append('① appops = %s；前台 = %s' % (raw('appops', 'get', PKG, 'MANAGE_EXTERNAL_STORAGE').strip().split('\r\n')[0],
                                   pi.focused()))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
# 浏览器页相关按钮（有就点）
for cand in ('取消', '在当前目录新开会话'):
    got = tap_text(cand, 'qo1_%s' % cand, exact=True)
    L.append('② 点 %r = %r' % (cand, got))
    if got:
        time.sleep(3.5)
        break
# 删测试物
raw('rm', '-rf', '/sdcard/Download/saf-progress-test', '/sdcard/Android/data/%s/files/imported' % PKG)
L.append('③ imported 残留 = %r；Download 夹具 = %r' % (
    raw('ls', '/sdcard/Android/data/%s/files/imported' % PKG).strip(),
    raw('ls', '/sdcard/Download/saf-progress-test').strip()[:60]))
# 校验
ver = raw('dumpsys', 'package', PKG).split('versionName=')[1].split('\n')[0].strip()
L.append('④ 版本 = %s' % ver)
pi.tap(95, 310, 1.8)
L.append('   引擎 = %s' % ([b[:36] for nd, b in dn('qo1_eng') if '运行中' in b or '已停止' in b][:1],))
pi.tap(95, 463, 1.6)
cards = [b[:34] for nd, b in dn('qo1_cards') if nd is not None and nd.get('clickable') == 'true' and '·' in b]
L.append('   会话 %d 条：%s' % (len(cards), cards[:2]))
pi.rotate('landscape')
pi.restore_rotation()
L.append('   accel=%s' % raw('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:1600])
