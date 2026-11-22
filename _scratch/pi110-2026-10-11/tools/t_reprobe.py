# -*- coding: utf-8 -*-
"""平板：在「关于」页点「重新探测版本」，复读**运行时** pi 版本。"""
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


def main():
    log('=== 重新探测运行时 pi 版本 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    log('foreground = %s' % th.assert_fg('reprobe'))
    xml = th.pi.dump('rp0')
    btn = None
    for n in th.nodes(xml):
        if n.get('clickable') == 'true' and '重新探测版本' in ((n.get('content-desc') or '') + (n.get('text') or '')):
            btn = n
            break
    if btn is None:
        log('FAIL: 未找到「重新探测版本」按钮（当前不在关于页？）')
    else:
        log('点「重新探测版本」 box=%s' % (btn['box'],))
        th.pi.tap(btn['cx'], btn['cy'], 1.5)
        time.sleep(8.0)
        d = th.pi.dump('rp1')
        for n in th.nodes(d):
            blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
            if '关于：' in blob or 'pi ' in blob and '内嵌' in blob:
                log('  %r' % blob.replace('\n', ' | ')[:240])
        img = th.pi.shot('reprobe.png')
        log('shot=reprobe.png nonwhite=%.4f' % th.pi.nonwhite(img))
    with io.open(os.path.join(th.OUT, 't_reprobe.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
