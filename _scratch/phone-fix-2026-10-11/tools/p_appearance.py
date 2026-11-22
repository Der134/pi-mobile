# -*- coding: utf-8 -*-
"""手机端：滚到「外观」卡并进入外观页，导出结构（给选择主题用）。

输出：<OUT>/p_appearance.txt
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


def tap_nav(label):
    xml = ph.dump('ap_nav_%s' % label)
    for n in ph.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            ph.tap(n['cx'], n['cy'], 2.0)
            return True
    return False


def main():
    log('=== 外观页探路 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    log('foreground = %s' % ph.assert_foreground('ap'))
    ph.keep_awake(True)
    tap_nav('设置')
    xml = ph.dump('ap_settings')
    hit = None
    for i in range(18):
        for n in ph.nodes(xml):
            d = n.get('content-desc') or ''
            if d.startswith('外观'):
                hit = n
                break
        if hit:
            log('[hit] 外观卡 box=%s clk=%s desc=%r' % (hit['box'], hit.get('clickable'), (hit.get('content-desc') or '')[:120]))
            break
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
        xml = ph.dump('ap_settings%d' % (i + 1))
    if hit is None:
        log('FAIL: 18 次滚动后仍未找到「外观」卡')
    else:
        ph.tap(hit['cx'], hit['cy'], 2.2)
        ph.assert_foreground('ap-appearance')
        d = ph.dump('ap_appearance')
        log('--- 外观页节点 ---')
        for n in ph.nodes(d):
            blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
            if blob:
                log('  box=%-26s clk=%-5s %r' % (n['box'], n.get('clickable'), blob.replace('\n', ' | ')[:120]))
        img = ph.shot('ap_appearance')
        log('shot=ap_appearance nonwhite=%.4f' % ph.nonwhite(img))
    with io.open(os.path.join(OUT, 'p_appearance.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
