# -*- coding: utf-8 -*-
"""平板：从 MCP 协议生态卡点「管理 →」进管理页，复核配置与黄字。

输出：<OUT>/tablet_mcp.txt + shots/tablet_mcp2.png
"""
import io
import os
import sys
import time

import th  # noqa: E402

LOG = []


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def main():
    log('=== 平板 MCP 复核 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    log('foreground = %s' % th.assert_fg('tmcp'))
    xml = th.pi.dump('tmcp0')
    hit = None
    for n in th.nodes(xml):
        if n.get('clickable') != 'true':
            continue
        d = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
        if '管理' in d and 'MCP' in d:
            hit = n
            break
    if hit is None:
        # 兜底：MCP 卡上的「管理」按钮（不含 MCP 字样）
        for n in th.nodes(xml):
            if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip().startswith('管理'):
                hit = n
                break
    if hit is None:
        log('FAIL: 未找到 MCP 卡的「管理 →」按钮')
    else:
        log('管理按钮 box=%s desc=%r' % (hit['box'], (hit.get('content-desc') or '')[:80]))
        th.tap(hit, 2.4)
        d = th.pi.dump('tmcp1')
        log('管理页空态 = %s；含 probe-oauth-phone = %s；含黄字 = %s'
            % ('未配置 MCP 服务器' in d, 'probe-oauth-phone' in d, 'MCP servers need attention' in d))
        nodes = [n for n in th.nodes(d)
                 if any(k in ((n.get('content-desc') or '') + (n.get('text') or ''))
                        for k in ('MCP 服务器', '未配置', '服务器'))]
        for n in nodes[:8]:
            blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
            log('  %s %r' % (n['box'], blob.replace('\n', ' | ')[:120]))
        img = th.pi.shot('tablet_mcp2.png')
        log('shot=tablet_mcp2.png size=%s nonwhite=%.4f' % (img.size, th.pi.nonwhite(img)))
    with io.open(os.path.join(th.OUT, 'tablet_mcp.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
