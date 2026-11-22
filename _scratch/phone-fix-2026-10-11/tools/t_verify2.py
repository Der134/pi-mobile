# -*- coding: utf-8 -*-
"""平板复核 v2：① 当前(02)引擎页遥测条 ② 还原 21 ③ MCP 配置空态。

平板把三格合并为一个宽扁语义节点 ⇒ 判据 = 含三标签的节点宽 > 2×高。
输出：<OUT>/tablet_verify2.txt + shots/tablet2_*.png
"""
import io
import os
import sys
import time

import th  # noqa: E402
import pick  # noqa: E402

LOG = []


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def tap_rail(label, wait=2.0):
    xml = th.pi.dump('t2_rail_%s' % label)
    for n in th.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            th.tap(n, wait)
            return True
    return False


def strip_info(tag):
    xml = th.pi.dump('t2_%s' % tag)
    row = None
    for n in th.nodes(xml):
        blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
        if 'RPC 延迟' in blob and ('APP 内存' in blob) and ('MCP 生态' in blob or 'MCP 节点' in blob):
            row = n
            break
    if row:
        x1, y1, x2, y2 = row['box']
        w, h = x2 - x1, y2 - y1
        log('  三格节点 box=%s ⇒ %dx%d，宽>2×高 = %s ⇒ 单行横排' % (row['box'], w, h, w > 2 * h))
        log('  节点文本 = %r' % (row.get('content-desc') or row.get('text') or '')[:160].replace('\n', ' | '))
    else:
        log('  未找到含三标签的节点')
    img = th.pi.shot('tablet2_%s.png' % tag)
    log('  shot=tablet2_%s.png size=%s nonwhite=%.4f' % (tag, img.size, th.pi.nonwhite(img)))


def main():
    log('=== 平板复核 v2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    log('foreground = %s' % th.assert_fg('t2'))
    th.pi.keep_awake(True)
    log('[1] 当前主题（应=02 swiss）引擎页')
    tap_rail('引擎')
    strip_info('theme02_engine')
    log('[2] 还原 21（PiPoC 浅色）')
    ok21 = pick.select(21)
    log('    pick 21 ok=%s' % ok21)
    tap_rail('引擎')
    strip_info('theme21_engine')
    log('[3] MCP 配置')
    tap_rail('设置')
    xml = th.pi.dump('t2_set')
    hit = None
    for i in range(14):
        for n in th.nodes(xml):
            if (n.get('content-desc') or '').startswith('MCP 协议生态'):
                hit = n
                break
        if hit:
            break
        th.swipe(1430, 2500, 1430, 1200, 400, 0.9)
        xml = th.pi.dump('t2_set%d' % (i + 1))
    if hit is None:
        log('    FAIL: 未找到 MCP 协议生态卡')
    else:
        log('    MCP 卡 box=%s desc=%r' % (hit['box'], (hit.get('content-desc') or '')[:80]))
        th.tap(hit, 2.4)
        d = th.pi.dump('t2_mcp')
        log('    管理页空态 = %s；含 probe-oauth-phone = %s；含黄字 = %s'
            % ('未配置 MCP 服务器' in d, 'probe-oauth-phone' in d, 'MCP servers need attention' in d))
        img = th.pi.shot('tablet2_mcp.png')
        log('    shot=tablet2_mcp.png nonwhite=%.4f' % th.pi.nonwhite(img))
    with io.open(os.path.join(th.OUT, 'tablet_verify2.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
