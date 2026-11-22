# -*- coding: utf-8 -*-
"""一次性探查：tc_tools.xml 里工具开关节点的真实属性（供 run.py 判据校准）。不接设备。"""
import io
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi110-2026-10-11\regression\tools')
import rh  # noqa: E402

xml = io.open(r'F:\workspace\pi-mobile\_scratch\pi110-2026-10-11\shots\tc_tools.xml',
              encoding='utf-8', errors='ignore').read()
out = []
for n in rh.nodes(xml):
    cls = (n.get('class') or '').split('.')[-1]
    if cls in ('Switch', 'CheckBox', 'ToggleButton', 'SwitchCompat'):
        out.append('box=%-26s clk=%-5s checked=%-5s text=%r desc=%r' % (
            n['box'], n.get('clickable'), n.get('checked'), n.get('text'), (n.get('content-desc') or '')[:40]))
print('\n'.join(out))
print('--- 所有 checked 属性非空的节点 ---')
for n in rh.nodes(xml):
    if n.get('checked') not in (None, '', 'false') or (n.get('checkable') == 'true'):
        print('box=%-26s clk=%-5s checked=%-5s checkable=%-5s class=%-8s text=%r desc=%r' % (
            n['box'], n.get('clickable'), n.get('checked'), n.get('checkable'),
            (n.get('class') or '').split('.')[-1], n.get('text'), (n.get('content-desc') or '')[:40]))
