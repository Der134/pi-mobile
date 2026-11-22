# -*- coding: utf-8 -*-
"""手机：设置→关于→重新探测版本，复读运行时 pi 版本 + 引擎页确认无过期横幅。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\phone-closeout-2026-10-10\tools')
import ph  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi110-2026-10-11'
ph.OUT = OUT
ph.SHOTS = os.path.join(OUT, 'shots')
os.makedirs(ph.SHOTS, exist_ok=True)
LOG = []


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def tap_nav(label, wait=2.0):
    xml = ph.dump('pv_nav_%s' % label)
    for n in ph.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            ph.tap(n['cx'], n['cy'], wait)
            return True
    return False


def main():
    log('=== 手机运行时版本复读 %s ===' % time.strftime('%H:%M:%S'))
    log('foreground = %s' % ph.assert_foreground('pv'))
    # 引擎页：确认无过期横幅
    tap_nav('引擎')
    d = ph.dump('pv_engine')
    stale = [n for n in ph.nodes(d) if '资产已过期' in ((n.get('content-desc') or '') + (n.get('text') or ''))]
    log('引擎页过期横幅 = %d 条 %r' % (len(stale), [n['box'] for n in stale[:2]]))
    for n in ph.nodes(d):
        blob = ((n.get('content-desc') or '') + (n.get('text') or '')).strip()
        if '引擎运行中' in blob or '引擎已停止' in blob:
            log('  引擎状态 = %r' % blob.replace('\n', ' | ')[:90])
    # 设置 → 关于
    tap_nav('设置')
    d = ph.dump('pv_set')
    hit = None
    for i in range(12):
        for n in ph.nodes(d):
            if (n.get('content-desc') or '').startswith('关于'):
                hit = n
                break
        if hit:
            break
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.8)
        d = ph.dump('pv_set%d' % (i + 1))
    if hit is None:
        log('FAIL: 未找到「关于」项')
    else:
        log('关于项 box=%s' % (hit['box'],))
        ph.tap(hit['cx'], hit['cy'], 2.2)
        d = ph.dump('pv_about')
        btn = None
        for n in ph.nodes(d):
            if n.get('clickable') == 'true' and '重新探测版本' in ((n.get('content-desc') or '') + (n.get('text') or '')):
                btn = n
                break
        if btn:
            log('点「重新探测版本」box=%s' % (btn['box'],))
            ph.tap(btn['cx'], btn['cy'], 1.5)
            time.sleep(9.0)
            d = ph.dump('pv_about2')
        for n in ph.nodes(d):
            blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
            if '关于：' in blob:
                log('  关于卡 = %r' % blob.replace('\n', ' | ')[:230])
    img = ph.shot('phone_runtime_version.png')
    log('shot=phone_runtime_version.png nonwhite=%.4f' % ph.nonwhite(img))
    log('终态前台 = %s' % ph.focused())
    with io.open(os.path.join(OUT, 'p_verify.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
