# -*- coding: utf-8 -*-
"""平板端复核：① 引擎页遥测条（当前 03）② 切 02 复核 ③ 还原 21 ④ MCP 配置空态。

输出：<OUT>/tablet_verify.txt + shots/tablet_*.png
"""
import io
import os
import sys
import time

import th  # noqa: E402  （已插入 scheme-sweep tools 路径并 import pi）
import pick  # noqa: E402

LABELS = ('RPC 延迟', 'APP 内存', 'MCP 节点', 'MCP 生态')
LOG = []


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def tap_rail(label):
    xml = th.pi.dump('tv_rail_%s' % label)
    for n in th.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            th.tap(n, 2.0)
            return True
    return False


def measure(tag):
    xml = th.pi.dump('tv_%s' % tag)
    found = []
    for n in th.nodes(xml):
        d = n.get('content-desc') or ''
        for k in LABELS:
            if d == k or (k in d and len(d) < 26):
                found.append((k, n['box']))
                break
    for k, box in found:
        log('    %-6s box=%s' % (k, box))
    if len(found) >= 3:
        ys = [b[1] for _, b in found[:3]]
        xs = [b[0] for _, b in found[:3]]
        log('    top-y 极差 = %d ⇒ %s；left-x = %s'
            % (max(ys) - min(ys), '横排' if max(ys) - min(ys) < 40 else '竖排', xs))
    else:
        log('    只找到 %d 个模块标签' % len(found))
    img = th.pi.shot('tablet_%s.png' % tag)
    log('    shot=tablet_%s.png size=%s nonwhite=%.4f' % (tag, img.size, th.pi.nonwhite(img)))


def main():
    log('=== 平板复核 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    log('foreground = %s' % th.assert_fg('tv'))
    th.pi.keep_awake(True)
    # ① 当前主题（前一轮遗留 = 03 glass）引擎页遥测条
    log('[1] 当前主题引擎页遥测条')
    tap_rail('引擎')
    measure('theme03_engine')
    # ② 切 02 swiss
    log('[2] 切主题 02（swiss）')
    ok2, how2, _ = pick.select(2)
    log('    pick 02 ok=%s (%s)' % (ok2, how2))
    tap_rail('引擎')
    measure('theme02_engine')
    # ③ 还原 21（官方浅色，默认）
    log('[3] 还原主题 21（PiPoC 浅色）')
    ok21, how21, _ = pick.select(21)
    log('    pick 21 ok=%s (%s)' % (ok21, how21))
    tap_rail('引擎')
    measure('theme21_engine')
    # ④ MCP 配置空态
    log('[4] 设置 → MCP 服务器管理')
    tap_rail('设置')
    xml = th.pi.dump('tv_set')
    hit = None
    for i in range(14):
        for n in th.nodes(xml):
            if (n.get('content-desc') or '').startswith('MCP 协议生态'):
                hit = n
                break
        if hit:
            break
        th.swipe(1430, 2500, 1430, 1200, 400, 0.9)
        xml = th.pi.dump('tv_set%d' % (i + 1))
    if hit is None:
        log('    FAIL: 未找到 MCP 协议生态卡')
    else:
        log('    MCP 卡 box=%s' % (hit['box'],))
        th.tap(hit, 2.4)
        d = th.pi.dump('tv_mcp')
        empty = '未配置 MCP 服务器' in d
        log('    MCP 管理页空态 = %s；含 MCP servers need attention = %s'
            % (empty, 'MCP servers need attention' in d))
        img = th.pi.shot('tablet_mcp.png')
        log('    shot=tablet_mcp.png nonwhite=%.4f' % th.pi.nonwhite(img))
    with io.open(os.path.join(th.OUT, 'tablet_verify.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
