# -*- coding: utf-8 -*-
"""盘点本轮回归 dump 的节点内容（不接设备）：引擎页有哪些卡、日志/工具卡文本、是否可滚动。"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rh  # noqa: E402

SH = os.path.join(rh.REG, 'shots')


def show(name, minlen=8, limit=60):
    p = os.path.join(SH, name)
    if not os.path.exists(p):
        print('!! 缺 %s' % name)
        return
    xml = io.open(p, encoding='utf-8', errors='ignore').read()
    print('=== %s（%d 字节，节点 %d）===' % (name, len(xml), len(rh.nodes(xml))))
    scroll = [(n.get('class') or '').split('.')[-1] for n in rh.nodes(xml) if n.get('scrollable') == 'true']
    print('  scrollable 节点 class = %s' % scroll)
    cnt = 0
    for n in rh.nodes(xml):
        b = rh.blob(n)
        if len(b) < minlen:
            continue
        print('  %-30s clk=%-5s scr=%-5s %r' % (n['box'], n.get('clickable'), n.get('scrollable'),
                                                b.replace('\n', ' | ')[:150]))
        cnt += 1
        if cnt >= limit:
            print('  ...（截断）')
            break


if __name__ == '__main__':
    show('engine_page.xml')
    print()
    show('engine_scroll5.xml')
