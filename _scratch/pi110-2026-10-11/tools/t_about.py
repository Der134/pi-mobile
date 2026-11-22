# -*- coding: utf-8 -*-
"""平板：设置→关于，读**运行时** pi 版本（设备内 cli.js --version 的探测结果）。

输出：<OUT>/t_about.txt
"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\phone-fix-2026-10-11\tools')
import th  # noqa: E402

th.OUT = r'F:\workspace\pi-mobile\_scratch\pi110-2026-10-11'
th.pi.SHOTS = os.path.join(th.OUT, 'shots')
os.makedirs(th.pi.SHOTS, exist_ok=True)
LOG = []


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def tap_rail(label):
    xml = th.pi.dump('ab_nav_%s' % label)
    for n in th.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            th.tap(n, 2.2)
            return True
    return False


def main():
    log('=== 平板关于页（运行时 pi 版本）%s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    log('foreground = %s' % th.assert_fg('about'))
    tap_rail('设置')
    xml = th.pi.dump('ab_set')
    hit = None
    for n in th.nodes(xml):
        d = (n.get('content-desc') or '')
        if d.startswith('关于'):
            hit = n
            break
    if hit is None:
        log('FAIL: 未找到「关于」导航项')
    else:
        log('关于项 box=%s desc=%r' % (hit['box'], (hit.get('content-desc') or '')[:60]))
        th.tap(hit, 2.2)
        d = th.pi.dump('ab_about')
        for n in th.nodes(d):
            blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
            if any(k in blob for k in ('pi ', 'node 26', '版本', 'assetVersion', '1.1.0', '1.0.4')):
                log('  %s clk=%s %r' % (n['box'], n.get('clickable'), blob.replace('\n', ' | ')[:220]))
        img = th.pi.shot('about_runtime.png')
        log('shot=about_runtime.png nonwhite=%.4f' % th.pi.nonwhite(img))
    with io.open(os.path.join(th.OUT, 't_about.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
