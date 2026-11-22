# -*- coding: utf-8 -*-
"""手机端复验：① MCP 列表空态；② 冷启动引擎后是否仍出现「MCP servers need attention」黄字。

输出：<OUT>/banner.txt + shots/banner_*.png（UTF-8）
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


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def by_prefix(xml, prefix):
    for n in ph.nodes(xml):
        if (n.get('content-desc') or '').startswith(prefix):
            return n
    return None


def open_hub():
    xml = ph.dump('vb_nav0')
    for i in range(16):
        hit = by_prefix(xml, 'MCP 服务器')
        if hit:
            ph.tap(hit['cx'], hit['cy'], 2.4)
            ph.assert_foreground('vb-hub')
            d = ph.dump('vb_hub')
            if 'MCP 服务器管理' in d:
                return d
            ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
            xml = ph.dump('vb_nav_re')
            hit = by_prefix(xml, 'MCP 服务器')
            if hit:
                ph.tap(hit['cx'], hit['cy'], 2.4)
                d = ph.dump('vb_hub')
                if 'MCP 服务器管理' in d:
                    return d
            continue
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
        xml = ph.dump('vb_nav%d' % (i + 1))
    return None


def main():
    log('=== 黄字横幅复验 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    log('foreground = %s' % ph.assert_foreground('banner'))
    ph.keep_awake(True)
    # ① MCP 列表空态
    xml = open_hub()
    log('[1] MCP 管理页：空态 = %s；含 probe-oauth-phone = %s'
        % ('未配置 MCP 服务器' in (xml or ''), 'probe-oauth-phone' in (xml or '')))
    img = ph.shot('vb_empty')
    log('    shot=vb_empty nonwhite=%.4f' % ph.nonwhite(img))
    # ② 冷启动 + 高密度采样横幅窗口
    log('[2] am force-stop + 冷启动，抓 12s 内横幅')
    ph.sh('am', 'force-stop', ph.PKG)
    time.sleep(1.2)
    ph.sh('am', 'start', '-n', ph.ACT)
    hits = []
    for i in range(12):
        time.sleep(1.0)
        try:
            d = ph.dump('vb_t%02d' % i)
        except Exception as e:  # noqa: BLE001
            d = ''
            log('    dump %02d 异常: %s' % (i, e))
        bad = ('MCP servers need attention' in d) or ('probe-oauth-phone' in d)
        if bad:
            hits.append(i)
            log('    第 %02d 屏 命中黄字（dump 含关键字）' % i)
        if i in (1, 3, 5):
            im = ph.shot('vb_t%02d' % i)
            log('    t=%02ds shot=vb_t%02d size=%s' % (i, i, im.size))
    log('    12s 内命中次数 = %d %s' % (len(hits), hits))
    log('    终态前台 = %s' % ph.focused())
    with io.open(os.path.join(OUT, 'banner.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
