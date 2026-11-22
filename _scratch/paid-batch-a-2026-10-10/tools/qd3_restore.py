# -*- coding: utf-8 -*-
"""QD3：现场恢复 + v1.2.32 回归冒烟（不追进度弹窗）——
 ① force-stop 选择器；② appops allow；③ /cd 回 pi agent/default；④ 删测试目录/夹具；⑤ 校验 App 运行 + 版本 + 引擎。"""
import io
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\qd3.txt'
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


L = []
L.append('=== QD3 恢复+回归 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))

# ① 关掉选择器
raw('am', 'force-stop', 'com.google.android.documentsui')
time.sleep(2.0)
L.append('① 前台 = %s' % pi.focused())
# ② 权限复原
raw('appops', 'set', '--uid', PKG, 'MANAGE_EXTERNAL_STORAGE', 'allow')
L.append('② appops = %s' % raw('appops', 'get', PKG, 'MANAGE_EXTERNAL_STORAGE').strip().split('\r\n')[0])

pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
# ③ /cd 回默认工作区（本地命令、不出网）
for nd, _ in dn('qd3_hint'):
    pass
hs = [(nd, nd['hint']) for nd, _ in dn('qd3_h') if nd is not None and nd.get('hint')]
comp = next((nd for nd, h in hs if h and '输入消息' in h), None)
if comp is None:
    tap = None
    for nd, b in dn('qd3_rail'):
        if nd is not None and b.strip() == '聊天' and nd.get('clickable') == 'true':
            pi.tap(nd['cx'], nd['cy'], 1.6)
            tap = True
            break
    time.sleep(1.4)
    hs = [(nd, nd['hint']) for nd, _ in dn('qd3_h2') if nd is not None and nd.get('hint')]
    comp = next((nd for nd, h in hs if h and '输入消息' in h), None)
L.append('③ composer = %r' % (None if comp is None else list(comp['box']),))
if comp is not None:
    pi.tap(comp['cx'], comp['cy'], 1.4)
    time.sleep(0.8)
    pi.sh('input', 'text', '/cd%s/storage/emulated/0/pi%sagent/default')
    time.sleep(0.8)
    pi.sh('input', 'keyevent', '66')
    time.sleep(5.0)
L.append('   切回提示 = %s' % ([b[:60] for nd, b in dn('qd3_after') if '正在进入工作区' in b or '工作区 ·' in b][:2],))

# ④ 删测试物
raw('rm', '-rf', '/sdcard/Android/data/com.pipocket.pipoc/files/imported',
    '/sdcard/Download/saf-progress-test', '/sdcard/Download/saf-import-test')
L.append('④ 残留 imported = %r' % (raw('ls', '/sdcard/Android/data/com.pipocket.pipoc/files/imported').strip(),))

# ⑤ 回归校验
L.append('⑤ 版本 = %s' % raw('dumpsys', 'package', PKG).split('versionName=')[1].split('\n')[0].strip())
pi.tap(95, 310, 1.6)
L.append('   引擎 = %s' % ([b[:40] for nd, b in dn('qd3_eng') if '运行中' in b or '已停止' in b][:1],))
pi.tap(95, 463, 1.5)
cards = [b[:40] for nd, b in dn('qd3_cards') if nd is not None and nd.get('clickable') == 'true' and '·' in b]
L.append('   会话 %d 条' % len(cards))
pi.rotate('landscape')
pi.restore_rotation()
L.append('   accel=%s' % raw('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:1800])
