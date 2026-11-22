# -*- coding: utf-8 -*-
"""PX1（A8 导入流程·阶段A）：打开 App → 引擎页工作区卡「更改」→ 目录浏览器 → 「免授权：导入系统目录」
→ 确认弹窗「开始导入」→ 等 SAF 选择器出现 → dump 其节点（不盲点）。"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\px1.txt'
PKG = 'com.pipocket.pipoc'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def tap_text(needle, tag, exact=False):
    for nd, b in dn(tag):
        if nd is None:
            continue
        if (b.strip() == needle) if exact else (needle in b):
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return b[:40]
    return None


L = []
L.append('=== PX1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.sh('am', 'force-stop', PKG)
time.sleep(2)
pi.sh('monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1')
time.sleep(12)
L.append('前台 = %s' % pi.focused())
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

# 引擎页
pi.tap(95, 310, 2.0)
L.append('引擎页 → 工作区卡「更改」= %r' % (tap_text('更改', 'px1_eng'),))
time.sleep(2.0)
L.append('浏览器页标志（「导入系统目录」）= %r' % (tap_text('免授权：导入系统目录', 'px1_banner'),))
time.sleep(1.6)
L.append('确认弹窗「开始导入」= %r' % (tap_text('开始导入', 'px1_dlg'),))
time.sleep(3.5)
L.append('等待后前台 = %s' % pi.focused())
img = pi.shot('px1_01_saf_picker')
L.append('截图 %s 非白=%.4f' % (img.size, pi.nonwhite(img)))

rows = [(nd, b) for nd, b in dn('px1_saf') if nd is not None and b.strip()]
L.append('SAF 选择器节点 %d 个（前 25）：' % len(rows))
for nd, b in rows[:25]:
    L.append('   %-40s %s' % (str(list(nd['box'])), b[:60]))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2600])
