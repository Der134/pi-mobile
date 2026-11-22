# -*- coding: utf-8 -*-
"""PXD：把工作区切回 /storage/emulated/0/pi agent/default（逐步 dump，不假设布局）。"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pxd.txt'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


L = []
L.append('=== PXD %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
pi.tap(95, 616, 2.0)
time.sleep(1.6)

# 找「工作区卡」：文本含 '/storage/emulated' 且 clickable
cands = [(nd, b) for nd, b in dn('pxd_chat') if nd is not None and '/storage/emulated' in b]
L.append('含路径节点 %d：' % len(cands))
for nd, b in cands[:5]:
    L.append('   clickable=%-5s %-40s %s' % (nd.get('clickable'), str(list(nd['box'])), b[:60]))
opened = False
for nd, b in cands:
    if nd.get('clickable') == 'true' and '工作区' in b:
        pi.tap(nd['cx'], nd['cy'], 2.2)
        opened = True
        break
L.append('点工作区卡 = %s' % opened)
time.sleep(2.4)
rows = [(nd, b) for nd, b in dn('pxd_pick') if nd is not None and b]
L.append('浏览器页（前 14）：')
for nd, b in rows[:14]:
    L.append('   clickable=%-5s %-40s %s' % (nd.get('clickable'), str(list(nd['box'])), b[:56]))

# 依次：共享存储 → pi agent → default
for label in ('共享存储', 'pi agent', 'default'):
    done = None
    for nd, b in dn('pxd_t_' + label):
        if nd is not None and b.strip() == label:
            pi.tap(nd['cx'], nd['cy'], 2.0)
            done = list(nd['box'])
            break
    L.append('点「%s」= %r' % (label, done))
    time.sleep(1.8)

enter = None
for nd, b in dn('pxd_enter'):
    if nd is not None and '在当前目录新开会话' in b:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        enter = b[:24]
        break
L.append('「在当前目录新开会话」= %r' % (enter,))
time.sleep(5.0)
rows = [b[:80] for nd, b in dn('pxd_after') if nd is not None and '工作区' in b or (nd is not None and '/storage/emulated' in b)]
L.append('切回后路径行 = %s' % (rows[:3],))
pi.rotate('landscape')
pi.restore_rotation()
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2000])
