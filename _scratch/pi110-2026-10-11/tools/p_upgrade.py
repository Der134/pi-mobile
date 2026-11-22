# -*- coding: utf-8 -*-
"""手机升级到 v1.3.0（pi 1.1.0）：重装引擎资产 → 强重启 → 复读运行时版本。

前置：APK 已 install -r（外部执行）。安全门：前台必须含 com.pipocket.pipoc。
按钮定位：窄屏引擎卡是**合并语义节点**（LESSONS L69）⇒ 卡内纵向扫描 + 状态文本判据。
输出：<OUT>/p_upgrade.txt + shots/phone_upgrade_*.png
"""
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
    xml = ph.dump('pu_nav_%s' % label)
    for n in ph.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            ph.tap(n['cx'], n['cy'], wait)
            return True
    return False


def main():
    log('=== 手机升级补装 %s ===' % time.strftime('%H:%M:%S'))
    log('foreground = %s' % ph.assert_foreground('pu'))
    ph.sh('am', 'start', '-n', ph.ACT)
    time.sleep(3.5)
    ph.assert_foreground('pu-launch')
    ph.keep_awake(True)
    tap_nav('引擎')
    xml = ph.dump('pu_engine')
    card = None
    for n in ph.nodes(xml):
        blob = ((n.get('content-desc') or '') + (n.get('text') or ''))
        if n.get('clickable') == 'true' and '重装引擎资产' in blob:
            card = n
            break
    if card is None:
        log('未找到「重装引擎资产」（可能资产已就绪或已在别处）')
    else:
        x1, y1, x2, y2 = card['box']
        cx = (x1 + x2) // 2
        log('卡 box=%s ⇒ 纵向扫描' % (card['box'],))
        hit = False
        for i in range(1, 12):
            y = y1 + int((y2 - y1) * i / 12.0)
            ph.tap(cx, y, 2.2)
            d = ph.dump('pu_try%d' % i)
            if any(k in d for k in ('已解压', '解压中', '重装中', '安装中', '安装完成')):
                log('  y=%d 命中进度文本' % y)
                hit = True
                break
            if '连通性自检' in d:
                log('  y=%d 命中：卡片已切 ready==true' % y)
                hit = True
                break
        log('触发结果 hit=%s' % hit)
    # 轮询 ready
    for i in range(40):
        time.sleep(3.0)
        d = ph.dump('pu_poll%02d' % i)
        if '连通性自检' in d:
            log('  t=%ds 出现「连通性自检」⇒ 资产就绪' % (i * 3))
            break
    # 强重启
    d = ph.dump('pu_ready')
    rr = None
    for n in ph.nodes(d):
        if n.get('clickable') == 'true' and '强制重启' in ((n.get('content-desc') or '') + (n.get('text') or '')):
            rr = n
            break
    if rr:
        log('点「强制重启」box=%s' % (rr['box'],))
        ph.tap(rr['cx'], rr['cy'], 1.5)
        d2 = ph.dump('pu_confirm')
        for n in ph.nodes(d2):
            if n.get('clickable') == 'true' and ('确认' in ((n.get('content-desc') or '') + (n.get('text') or ''))):
                ph.tap(n['cx'], n['cy'], 1.5)
                break
    else:
        log('[warn] 未找到强制重启键')
    time.sleep(8.0)
    # 关于页复读运行时版本
    tap_nav('设置')
    d = ph.dump('pu_set')
    hit = None
    for i in range(10):
        for n in ph.nodes(d):
            if (n.get('content-desc') or '').startswith('关于'):
                hit = n
                break
        if hit:
            break
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.8)
        d = ph.dump('pu_set%d' % (i + 1))
    if hit:
        ph.tap(hit['cx'], hit['cy'], 2.2)
        d = ph.dump('pu_about')
        re_btn = None
        for n in ph.nodes(d):
            if n.get('clickable') == 'true' and '重新探测版本' in ((n.get('content-desc') or '') + (n.get('text') or '')):
                re_btn = n
                break
        if re_btn:
            log('点「重新探测版本」')
            ph.tap(re_btn['cx'], re_btn['cy'], 1.5)
            time.sleep(8.0)
            d = ph.dump('pu_about2')
        for n in ph.nodes(d):
            blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
            if '关于：' in blob:
                log('  关于卡 = %r' % blob.replace('\n', ' | ')[:220])
    img = ph.shot('phone_upgrade_about.png')
    log('shot=phone_upgrade_about.png nonwhite=%.4f' % ph.nonwhite(img))
    log('终态前台 = %s' % ph.focused())
    with io.open(os.path.join(OUT, 'p_upgrade.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
