# -*- coding: utf-8 -*-
"""手机现场探针（只读）：dump 当前屏 + 写可点节点/关键文本到 UTF-8 日志，供后续脚本取坐标。

用法：python probe.py <tag>
输出：<OUT>/probe-<tag>.txt（UTF-8，用 read 工具查看，避免控制台编码问题）
"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\phone-closeout-2026-10-10\tools')
import ph  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\phone-fix-2026-10-11'
ph.OUT = OUT
ph.SHOTS = os.path.join(OUT, 'shots')
os.makedirs(ph.SHOTS, exist_ok=True)


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else 'probe'
    lines = []
    f = ph.assert_foreground('probe')
    lines.append('foreground = %s' % f)
    xml = ph.dump(tag)
    lines.append('nodes total = %d' % len(ph.nodes(xml)))
    lines.append('--- clickable ---')
    for n in ph.nodes(xml):
        if n.get('clickable') != 'true':
            continue
        d = (n.get('content-desc') or '').replace('\n', ' | ')
        t = (n.get('text') or '').replace('\n', ' | ')
        lines.append('  box=%-26s cx=%4d cy=%4d desc=%r text=%r'
                     % (n['box'], n['cx'], n['cy'], d[:70], t[:40]))
    lines.append('--- key text ---')
    for n in ph.nodes(xml):
        blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
        if any(k in blob for k in ('MCP', '未配置', '删除', '设置', '引擎', '会话', '聊天', '服务器', '主题')):
            lines.append('  box=%-26s desc=%r text=%r'
                         % (n['box'], (n.get('content-desc') or '')[:120], (n.get('text') or '')[:60]))
    log = os.path.join(OUT, 'probe-%s.txt' % tag)
    with io.open(log, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')
    print('wrote %s (%d nodes)' % (log, len(ph.nodes(xml))))


if __name__ == '__main__':
    main()
