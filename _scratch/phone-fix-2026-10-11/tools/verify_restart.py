# -*- coding: utf-8 -*-
"""手机端复验②：冷启动后 20s 采样，UI dump + 引擎日志均不得再出现 MCP 黄字。

输出：<OUT>/restart_check.txt + shots/restart_*.png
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
BAD = ('MCP servers need attention', 'probe-oauth-phone', 'mcp-auth')


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def main():
    log('=== 冷启动复验 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    log('foreground = %s' % ph.assert_foreground('restart'))
    ph.keep_awake(True)
    ph.sh('am', 'force-stop', ph.PKG)
    time.sleep(1.2)
    ph.sh('am', 'start', '-n', ph.ACT)
    hits = []
    notify_lines = []
    for i in range(20):
        time.sleep(1.0)
        d = ph.dump('rs_t%02d' % i)
        for k in BAD:
            if k in d:
                hits.append((i, k))
        n = d.count('[ext-ui notify]')
        if n:
            notify_lines.append((i, n))
        if i in (2, 6, 10, 16):
            im = ph.shot('restart_t%02d' % i)
            log('  t=%02ds shot=restart_t%02d.png nonwhite=%.4f' % (i, i, ph.nonwhite(im)))
    log('20s 内关键词命中 = %s' % (hits,))
    log('20s 内 [ext-ui notify] 出现帧 = %s' % (notify_lines,))
    d = ph.dump('rs_final')
    log('终态前台 = %s' % ph.focused())
    log('终态 dump 含 "引擎"/"运行中" = %s / %s'
        % ('引擎' in d, ('引擎运行中' in d or '运行中' in d)))
    log('终态 dump 含 MCP 黄字 = %s' % ('MCP servers need attention' in d))
    with io.open(os.path.join(OUT, 'restart_check.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
