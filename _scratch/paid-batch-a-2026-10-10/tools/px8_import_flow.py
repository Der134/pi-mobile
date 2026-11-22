# -*- coding: utf-8 -*-
"""PX8：确保横屏 → 聊天页工作区卡 → 浏览器 → 未授权横幅出现 → 点「免授权：导入系统目录」→ 确认 → SAF。"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\px8.txt'


def dn(tag):
    return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
            for nd in pi.nodes(pi.dump(tag))]


L = []
L.append('=== PX8 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
for _ in range(4):
    if pi.shot_size() == (3200, 2136):
        break
    pi.rotate('landscape')
    time.sleep(1.5)
L.append('尺寸 = %s；前台 = %s' % (pi.shot_size(), pi.focused()))

pi.tap(95, 616, 2.0)   # 聊天
time.sleep(1.4)
hit = None
for nd, b in dn('px8_chat'):
    if nd is not None and nd.get('clickable') == 'true' and '工作区' in b and '/storage' in b:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        hit = list(nd['box'])
        break
L.append('点工作区卡 = %r' % (hit,))
time.sleep(2.2)

rows = [(nd, b) for nd, b in dn('px8_picker') if nd is not None and b.strip()]
L.append('浏览器页节点 %d：' % len(rows))
for nd, b in rows[:20]:
    L.append('   clickable=%-5s %-40s %s' % (nd.get('clickable'), str(list(nd['box'])), b[:64]))

tap = None
for nd, b in dn('px8_picker2'):
    if nd is not None and '导入系统目录' in b:
        pi.tap(nd['cx'], nd['cy'], 1.8)
        tap = (list(nd['box']), b[:40])
        break
L.append('点导入入口 = %r' % (tap,))
time.sleep(1.8)
dlg = [b[:26] for nd, b in dn('px8_dlg') if nd is not None and b.strip()]
L.append('弹窗 = %s' % (dlg[:8],))
for nd, b in dn('px8_dlg2'):
    if nd is not None and b.strip() == '开始导入':
        pi.tap(nd['cx'], nd['cy'], 1.8)
        break
time.sleep(4.5)
L.append('等后前台 = %s' % pi.focused())
img = pi.shot('px8_01_saf')
L.append('截图 %s 非白=%.4f' % (img.size, pi.nonwhite(img)))
saf = [(nd, b) for nd, b in dn('px8_saf') if nd is not None and b.strip()]
L.append('SAF 节点 %d：' % len(saf))
for nd, b in saf[:24]:
    L.append('   %-40s %s' % (str(list(nd['box'])), b[:62]))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2800])
