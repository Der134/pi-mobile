# -*- coding: utf-8 -*-
"""PZ2：竖屏标定修正 —— 用 rail 文本进设置 → 外观 → 选择主题，dump 竖屏选择器网格。"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pz2.txt'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def tap_exact(text, tag):
    for nd, b in dn(tag):
        if nd is not None and b.strip() == text and nd.get('clickable') == 'true':
            pi.tap(nd['cx'], nd['cy'], 1.8)
            return list(nd['box'])
    return None


L = []
L.append('=== PZ2 竖屏标定 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
L.append('尺寸 = %s' % (pi.shot_size(),))
L.append('点 rail 设置 = %r' % (tap_exact('设置', 'pz2_a'),))
time.sleep(1.6)
L.append('点「外观」= %r' % (tap_exact('外观', 'pz2_b'),))
time.sleep(1.2)
L.append('点「选择主题」= %r' % (tap_exact('选择主题', 'pz2_c'),))
time.sleep(1.8)
img = pi.shot('pz2_01_picker_portrait')
L.append('选择器截图 %s 非白=%.4f' % (img.size, pi.nonwhite(img)))
L.append('选择器节点（前 24）：')
for nd, b in [(nd, b) for nd, b in dn('pz2_pick') if nd is not None and b.strip()][:24]:
    L.append('   %-42s %s' % (str(list(nd['box'])), b[:54]))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2200])
