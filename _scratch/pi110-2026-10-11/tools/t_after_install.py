# -*- coding: utf-8 -*-
"""平板装机后探路（只读）：资产过期横幅 / 引擎状态 / 版本卡片。

输出：<OUT>/t_after_install.txt（UTF-8）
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


def main():
    log('=== 平板装机后探路 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    th.pi.sh('am', 'start', '-n', 'com.pipocket.pipoc/com.pipocket.pipocket.MainActivity')
    time.sleep(4.0)
    log('foreground = %s' % th.assert_fg('after-install'))
    xml = th.pi.dump('ai0')
    keys = ('资产', '重装', '引擎', 'pi 1.', 'assetVersion', '版本', '运行中', '停止')
    log('--- 关键节点 ---')
    for n in th.nodes(xml):
        blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
        if any(k in blob for k in keys):
            log('  box=%-28s clk=%-5s %r' % (n['box'], n.get('clickable'), blob.replace('\n', ' | ')[:160]))
    img = th.pi.shot('after_install_engine.png')
    log('shot=after_install_engine.png size=%s nonwhite=%.4f' % (img.size, th.pi.nonwhite(img)))
    with io.open(os.path.join(th.OUT, 't_after_install.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
