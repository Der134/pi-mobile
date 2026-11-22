# -*- coding: utf-8 -*-
"""平板：冷启动后 15s 采样，确认无 MCP 黄字。

输出：<OUT>/tablet_banner.txt + shots/tablet_banner_*.png
"""
import io
import os
import sys
import time

import th  # noqa: E402

LOG = []
BAD = ('MCP servers need attention', 'probe-oauth-phone', 'mcp-auth')


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def main():
    log('=== 平板冷启动黄字复验 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    log('foreground = %s' % th.assert_fg('tbanner'))
    th.pi.keep_awake(True)
    th.pi.sh('am', 'force-stop', th.pi.PKG)
    time.sleep(1.5)
    th.pi.sh('am', 'start', '-n', 'com.pipocket.pipoc/com.pipocket.pipocket.MainActivity')
    hits = []
    notify = []
    for i in range(15):
        time.sleep(1.0)
        try:
            d = th.pi.dump('tb_t%02d' % i)
        except Exception as e:  # noqa: BLE001
            d = ''
            log('  dump %02d 异常 %s' % (i, e))
        for k in BAD:
            if k in d:
                hits.append((i, k))
        if '[ext-ui notify]' in d:
            notify.append(i)
        if i in (3, 8, 13):
            im = th.pi.shot('tablet_banner_t%02d.png' % i)
            log('  t=%02ds shot=tablet_banner_t%02d.png size=%s nonwhite=%.4f'
                % (i, i, im.size, th.pi.nonwhite(im)))
    log('15s 内关键词命中 = %s' % (hits,))
    log('15s 内 [ext-ui notify] 帧 = %s' % (notify,))
    log('终态前台 = %s' % th.pi.focused())
    with io.open(os.path.join(th.OUT, 'tablet_banner.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
