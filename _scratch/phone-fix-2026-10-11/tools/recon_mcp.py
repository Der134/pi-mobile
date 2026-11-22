# -*- coding: utf-8 -*-
"""手机端黄字根因复核（只读）：设置 → MCP 服务器管理，导出已配置服务器清单。

输出：<OUT>/recon.txt（UTF-8）+ shots/recon_*.png
"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\phone-closeout-2026-10-10\tools')
import ph  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\phone-fix-2026-10-11'
ph.OUT = OUT
ph.SHOTS = os.path.join(OUT, 'shots')
os.makedirs(ph.SHOTS, exist_ok=True)
LOG = []


def log(msg):
    LOG.append(str(msg))
    print(str(msg).encode('ascii', 'replace').decode('ascii'))


def by_prefix(xml, prefix, clickable=None):
    for n in ph.nodes(xml):
        if clickable is not None and (n.get('clickable') == 'true') != clickable:
            continue
        if (n.get('content-desc') or '').startswith(prefix):
            return n
    return None


def open_hub():
    """滚到 MCP 服务器卡并进入管理页。返回管理页 XML。"""
    xml = ph.dump('recon_nav0')
    for i in range(16):
        hit = by_prefix(xml, 'MCP 服务器')
        if hit:
            log('[hub] 卡 box=%s desc=%r' % (hit['box'], (hit.get('content-desc') or '')[:80]))
            ph.tap(hit['cx'], hit['cy'], 2.4)
            ph.assert_foreground('recon-hub')
            d = ph.dump('recon_hub')
            if 'MCP 服务器管理' in d:
                return d
            log('[hub] 首次点击未导航（desc 无「MCP 服务器管理」），补滚后重点')
            ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
            xml = ph.dump('recon_nav_re')
            hit = by_prefix(xml, 'MCP 服务器')
            if hit:
                ph.tap(hit['cx'], hit['cy'], 2.4)
                d = ph.dump('recon_hub')
                if 'MCP 服务器管理' in d:
                    return d
            continue
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
        xml = ph.dump('recon_nav%d' % (i + 1))
    return None


def main():
    log('=== 手机 MCP 复核 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    log('foreground = %s' % ph.assert_foreground('recon'))
    ph.keep_awake(True)
    xml = open_hub()
    if xml is None:
        log('FAIL: 未进入 MCP 服务器管理页')
    else:
        log('--- 管理页节点（含 MCP/服务器/删除/未配置）---')
        for n in ph.nodes(xml):
            blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
            if any(k in blob for k in ('MCP', '服务器', '删除', '未配置', '连接', '登录')):
                log('  box=%-26s click=%s desc=%r' % (n['box'], n.get('clickable'), blob[:160].replace('\n', ' | ')))
        img = ph.shot('recon_hub')
        log('shot = shots/recon_hub.png size=%s nonwhite=%.4f' % (img.size, ph.nonwhite(img)))
    with io.open(os.path.join(OUT, 'recon.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')


if __name__ == '__main__':
    main()
