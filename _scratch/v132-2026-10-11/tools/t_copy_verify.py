# -*- coding: utf-8 -*-
"""平板（只读）：v1.3.2 文案复核 —— 「MCP 服务器（pi 内建）」「自 1.0.4」+ 关于页版本号。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\v132-2026-10-11'
pi.SHOTS = os.path.join(OUT, 'shots')
os.makedirs(pi.SHOTS, exist_ok=True)
LOG = []


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def tap_rail(label, wait=2.2):
    xml = pi.dump('cv_nav_%s' % label)
    for n in pi.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            pi.tap(n['cx'], n['cy'], wait)
            return True
    return False


def main():
    log('=== v1.3.2 文案复核 %s ===' % time.strftime('%H:%M:%S'))
    log('前台 = %s' % pi.focused())
    if 'com.pipocket.pipoc' not in pi.focused():
        log('FAIL 安全门：前台非 PiPocket ⇒ 零输入退出')
        return
    tap_rail('设置')
    xml = pi.dump('cv_set')
    hit = None
    for i in range(14):
        for n in pi.nodes(xml):
            blob = ((n.get('content-desc') or '') + (n.get('text') or ''))
            if 'MCP 服务器' in blob or '（pi 内建）' in blob:
                hit = n
                break
        if hit:
            break
        pi.swipe(1430, 2500, 1430, 1300, 400, 0.8)
        xml = pi.dump('cv_set%d' % (i + 1))
    if hit is None:
        log('FAIL: 未滚到 MCP 文案区')
    else:
        log('MCP 行 = %r' % ((hit.get('content-desc') or '') or (hit.get('text') or ''))[:150])
    # 全屏扫描：旧文案是否还在
    allblob = []
    for n in pi.nodes(xml):
        allblob.append(((n.get('content-desc') or '') + '\n' + (n.get('text') or '')))
    joined = '\n'.join(allblob)
    log('含「pi 1.0.4 内建」 = %s' % ('pi 1.0.4 内建' in joined))
    log('含「（pi 内建）」 = %s' % ('（pi 内建）' in joined))
    log('含「自 1.0.4」 = %s' % ('自 1.0.4' in joined))
    log('含「(1.0.4)」旧徽标 = %s' % ('(1.0.4)' in joined))
    img = pi.shot('copy_settings.png')
    log('shot=copy_settings.png')
    # 关于页版本
    for i in range(14):
        for n in pi.nodes(xml):
            if (n.get('content-desc') or '').startswith('关于'):
                pi.tap(n['cx'], n['cy'], 2.2)
                break
        break
    xd = pi.dump('cv_about')
    for n in pi.nodes(xd):
        blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
        if '关于：' in blob:
            log('关于卡 = %r' % blob.replace('\n', ' | ')[:150])
    img2 = pi.shot('copy_about.png')
    log('shot=copy_about.png')
    log('终态前台 = %s' % pi.focused())
    with io.open(os.path.join(OUT, 't_copy_verify.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
