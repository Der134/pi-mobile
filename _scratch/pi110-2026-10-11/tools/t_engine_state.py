# -*- coding: utf-8 -*-
"""平板：进引擎页，读版本/资产/横幅状态（只读）。

输出：<OUT>/t_engine_state.txt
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
    log('=== 平板引擎页状态 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    log('foreground = %s' % th.assert_fg('engine-state'))
    xml = th.pi.dump('es_nav')
    for n in th.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == '引擎':
            th.tap(n, 2.2)
            break
    xml = th.pi.dump('es_engine')
    keys = ('资产', '重装', 'pi 版本', 'assetVersion', '1.0.4', '1.1.0', '引擎运行中', '引擎已停止', '连通性自检', '强制重启')
    log('--- 关键节点 ---')
    for n in th.nodes(xml):
        blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
        if any(k in blob for k in keys):
            log('  box=%-28s clk=%-5s %r' % (n['box'], n.get('clickable'), blob.replace('\n', ' | ')[:200]))
    img = th.pi.shot('engine_state.png')
    log('shot=engine_state.png size=%s nonwhite=%.4f' % (img.size, th.pi.nonwhite(img)))
    with io.open(os.path.join(th.OUT, 't_engine_state.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
