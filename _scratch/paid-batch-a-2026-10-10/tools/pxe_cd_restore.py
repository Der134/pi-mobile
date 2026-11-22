# -*- coding: utf-8 -*-
"""PXE：用 `/cd` 本地命令把工作区切回 /storage/emulated/0/pi agent/default（零成本、不出网）。
输入框按 hint（输入消息…）定位 —— A7 审计已确认它带 hint 但无 text/content-desc。"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pxe.txt'
TARGET = '/storage/emulated/0/pi agent/default'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def hints(tag):
    out = []
    for nd, _ in dn(tag):
        if nd is not None and nd.get('hint'):
            out.append((nd, nd['hint']))
    return out


L = []
L.append('=== PXE %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
pi.tap(95, 616, 2.0)   # 聊天
time.sleep(1.6)

hs = hints('pxe_hints')
L.append('带 hint 的节点：%s' % ([(list(nd['box']), h[:24]) for nd, h in hs],))
comp = None
for nd, h in hs:
    if '输入消息' in h:
        comp = nd
        break
if comp is None:
    L.append('!! 找不到 composer')
else:
    pi.tap(comp['cx'], comp['cy'], 1.6)
    time.sleep(1.0)
    txt = '/cd%s%s' % ('%s', TARGET.replace(' ', '%s'))
    pi.sh('input', 'text', txt)
    time.sleep(1.0)
    pi.sh('input', 'keyevent', '66')
    time.sleep(5.0)
L.append('已发送 /cd（本地命令，不出网）')
img = pi.shot('pxe_01_after_cd')
L.append('截图 %s 非白=%.4f' % (img.size, pi.nonwhite(img)))
rows = [b[:90] for nd, b in dn('pxe_after') if nd is not None and ('/storage/emulated' in b or '已切' in b or '工作区' in b)]
L.append('路径相关行：')
for r in rows[:6]:
    L.append('   ' + r)
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:1800])
