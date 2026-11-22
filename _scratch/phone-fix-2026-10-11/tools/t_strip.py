# -*- coding: utf-8 -*-
"""平板/手机通用：读取当前页顶部遥测条三模块几何 + 截图。

用法：python t_strip.py <tag>
判据：三个模块标签的 top-y 极差 < 40px ⇒ 横排；同 x 递增。
"""
import os
import sys

import th

LABELS = ('RPC 延迟', 'APP 内存', 'MCP 节点', 'MCP 生态')


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else 'tstrip'
    th.log('=== 遥测条几何 %s（%s）===' % (tag, th.pi.out_tag if hasattr(th.pi, 'out_tag') else ''))
    th.log('foreground = %s' % th.assert_fg(tag))
    xml = th.pi.dump('strip_%s' % tag)
    found = []
    for n in th.nodes(xml):
        d = n.get('content-desc') or ''
        for k in LABELS:
            if k in d:
                found.append((k, n['box'], n['cx'], n['cy']))
                break
    for k, box, cx, cy in found:
        th.log('  %-6s box=%-28s cx=%4d cy=%4d' % (k, box, cx, cy))
    if len(found) >= 3:
        ys = [b[1] for _, b, _, _ in found[:3]]
        xs = [b[0] for _, b, _, _ in found[:3]]
        spread_y = max(ys) - min(ys)
        th.log('  三模块 top-y 极差 = %d ⇒ %s；left-x = %s' % (spread_y, '横排' if spread_y < 40 else '疑似竖排', xs))
    else:
        th.log('  只找到 %d 个模块标签（期望 ≥3）' % len(found))
    img = th.pi.shot('strip_%s.png' % tag)
    th.log('  shot = %s size=%s' % ('strip_%s.png' % tag, img.size))
    th.save('strip_%s.txt' % tag)


if __name__ == '__main__':
    main()
