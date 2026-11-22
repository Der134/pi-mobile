# -*- coding: utf-8 -*-
"""平板现场探针（只读）：dump 当前屏 + 写可点节点/关键文本到 UTF-8 日志。"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\phone-fix-2026-10-11'


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else 'tprobe'
    f = pi.focused()
    xml = pi.dump(tag)
    size = pi.shot_size()
    lines = ['foreground = %s' % f, 'shot_size = %s' % (size,), 'nodes = %d' % len(pi.nodes(xml))]
    lines.append('--- clickable ---')
    for n in pi.nodes(xml):
        if n.get('clickable') != 'true':
            continue
        d = (n.get('content-desc') or '').replace('\n', ' | ')
        t = (n.get('text') or '').replace('\n', ' | ')
        lines.append('  box=%-28s cx=%4d cy=%4d desc=%r text=%r'
                     % (n['box'], n['cx'], n['cy'], d[:80], t[:40]))
    lines.append('--- key text ---')
    for n in pi.nodes(xml):
        blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
        if any(k in blob for k in ('MCP', '未配置', '删除', '设置', '引擎', '主题', '遥测', 'RPC')):
            lines.append('  box=%-28s desc=%r text=%r'
                         % (n['box'], (n.get('content-desc') or '')[:140], (n.get('text') or '')[:70]))
    p = os.path.join(OUT, 'tprobe-%s.txt' % tag)
    with io.open(p, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')
    print('wrote %s' % p)


if __name__ == '__main__':
    main()
