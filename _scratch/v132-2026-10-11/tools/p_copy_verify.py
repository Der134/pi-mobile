# -*- coding: utf-8 -*-
"""手机（只读）：v1.3.2 文案复核 —— 「MCP 服务器（pi 内建）」「自 1.0.4」+ 关于页版本。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\phone-closeout-2026-10-10\tools')
import ph  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\v132-2026-10-11'
ph.OUT = OUT
ph.SHOTS = os.path.join(OUT, 'shots_phone')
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
    log('=== 手机 v1.3.2 文案复核 %s ===' % time.strftime('%H:%M:%S'))
    log('前台 = %s' % ph.focused())
    if 'com.pipocket.pipoc' not in ph.focused():
        log('FAIL 安全门：前台非 PiPocket ⇒ 零输入退出')
        return
    ph.keep_awake(True)
    tap_nav('设置')
    xml = ph.dump('pv_set')
    joined = ''
    for i in range(14):
        joined = '\n'.join(((n.get('content-desc') or '') + '\n' + (n.get('text') or '')) for n in ph.nodes(xml))
        if 'MCP 服务器' in joined or 'pi 建' in joined or '内建' in joined:
            break
        ph.swipe(720, 2600, 720, 1200, ms=400, wait=0.8)
        xml = ph.dump('pv_set%d' % (i + 1))
    log('含「pi 1.0.4 内建」 = %s' % ('pi 1.0.4 内建' in joined))
    log('含「（pi 内建）」 = %s' % ('（pi 内建）' in joined))
    log('含「自 1.0.4」 = %s' % ('自 1.0.4' in joined))
    log('含旧徽标「(1.0.4)」 = %s' % ('(1.0.4)' in joined))
    for n in ph.nodes(xml):
        blob = ((n.get('content-desc') or '') + (n.get('text') or '')).strip()
        if 'MCP 服务器' in blob or 'MCP 协议生态' in blob:
            log('  命中行 = %r' % blob.replace('\n', ' | ')[:120])
    img = ph.shot('phone_copy_settings.png')
    log('shot=phone_copy_settings.png nonwhite=%.4f' % ph.nonwhite(img))
    # 关于页
    hit = None
    for i in range(14):
        for n in ph.nodes(xml):
            if (n.get('content-desc') or '').startswith('关于'):
                hit = n
                break
        if hit:
            break
        ph.swipe(720, 2600, 720, 1200, ms=400, wait=0.8)
        xml = ph.dump('pv_about%d' % (i + 1))
    if hit:
        ph.tap(hit['cx'], hit['cy'], 2.2)
        xd = ph.dump('pv_about')
        for n in ph.nodes(xd):
            blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
            if '关于：' in blob:
                log('关于卡 = %r' % blob.replace('\n', ' | ')[:170])
        img2 = ph.shot('phone_copy_about.png')
        log('shot=phone_copy_about.png nonwhite=%.4f' % ph.nonwhite(img2))
    else:
        log('FAIL: 未找到「关于」项')
    log('终态前台 = %s' % ph.focused())
    with io.open(os.path.join(OUT, 't_copy_verify_phone.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
