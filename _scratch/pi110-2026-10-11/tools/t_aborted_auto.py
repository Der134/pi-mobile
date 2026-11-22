# -*- coding: utf-8 -*-
"""平板自动补验：切英文 IME → 手打式输入 sleep 12 → 运行中点停止 → 抓 aborted/durationMs → 还原 IME。

纪律：前台安全门；结束后必须把 IME 还原为原值并复读。
输出：<OUT>/t_aborted_auto.txt + shots/aborted_auto_*.png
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
S = '02888C1205441540'
ORIG_IME = 'com.iflytek.inputmethod.miui/.FlyIME'
EN_IME = 'com.snapchat.android/com.snap.keyboard.lib.SnapKeyboardIME'


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def dev(*args, timeout=120):
    return th.pi.sh(*args, timeout=timeout)


def tap_rail(label, wait=2.0):
    xml = th.pi.dump('aa_nav_%s' % label)
    for n in th.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            th.tap(n, wait)
            return True
    return False


def set_ime(ime):
    dev('ime', 'set', ime)
    time.sleep(1.5)
    cur = dev('settings', 'get', 'secure', 'default_input_method').strip()
    log('  IME 复读 = %s' % cur)
    return cur


def main():
    log('=== 平板自动补验 aborted/durationMs %s ===' % time.strftime('%H:%M:%S'))
    log('foreground = %s' % th.assert_fg('aborted-auto'))
    log('原始 IME 复读 = %s' % dev('settings', 'get', 'secure', 'default_input_method').strip())
    try:
        log('[1] 切英文 IME')
        set_ime(EN_IME)
        log('[2] 聊天页输入')
        tap_rail('聊天')
        xml = th.pi.dump('aa_chat')
        comp = None
        for n in th.nodes(xml):
            if 'EditText' in (n.get('class') or ''):
                comp = n
                break
        if comp is None:
            log('FAIL: 未找到输入框')
            return
        th.pi.tap(comp['cx'], comp['cy'], 1.0)
        prompt = 'Use%sthe%sbash%stool%sto%srun:%ssleep%s12'
        dev('input', 'text', prompt)
        time.sleep(1.0)
        d = th.pi.dump('aa_typed')
        for n in th.nodes(d):
            blob = ((n.get('content-desc') or '') + (n.get('text') or '')).strip()
            if 'bash' in blob or 'sleep' in blob:
                log('  输入框内容 = %r' % blob[:80])
        send = None
        for n in th.nodes(d):
            if n.get('clickable') == 'true' and '发送' in ((n.get('content-desc') or '') + (n.get('text') or '')):
                send = n
                break
        if send is None:
            log('FAIL: 未找到发送键')
            return
        th.pi.tap(send['cx'], send['cy'], 1.0)
        log('[3] 已发送，等运行中…')
        running = False
        t0 = time.time()
        while time.time() - t0 < 60:
            xml = th.pi.dump('aa_run')
            for n in th.nodes(xml):
                blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or ''))
                if '运行中' in blob:
                    log('  t=%.0fs 运行中卡片 = %r' % (time.time() - t0, blob.replace('\n', ' | ')[:140]))
                    running = True
                    break
            if running:
                break
            time.sleep(1.0)
        if running:
            th.pi.shot('aborted_auto_01_running.png')
            stop = None
            xml = th.pi.dump('aa_stop')
            for n in th.nodes(xml):
                if n.get('clickable') == 'true' and '停止' in ((n.get('content-desc') or '') + (n.get('text') or '')):
                    stop = n
                    break
            if stop is None:
                log('  [warn] 未找到停止键；列出可点动作：')
                for n in th.nodes(xml):
                    if n.get('clickable') == 'true':
                        log('    %s %r' % (n['box'], ((n.get('content-desc') or '') + (n.get('text') or ''))[:36]))
            else:
                log('  点停止 box=%s' % (stop['box'],))
                th.pi.tap(stop['cx'], stop['cy'], 1.0)
        else:
            log('  [warn] 60s 内未见「运行中」（模型可能没走 bash）')
        log('[4] 等「已中止」/终态…')
        aborted_hit = None
        t1 = time.time()
        while time.time() - t1 < 60:
            xml = th.pi.dump('aa_after')
            for n in th.nodes(xml):
                blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
                if '已中止' in blob or '执行成功' in blob or '执行失败' in blob:
                    log('  t=%.0fs 卡片 = %r' % (time.time() - t1, blob.replace('\n', ' | ')[:180]))
                    if '已中止' in blob:
                        aborted_hit = blob
            if aborted_hit:
                th.pi.shot('aborted_auto_02_aborted.png')
                break
            time.sleep(1.5)
        log('[5] 终态截图')
        img = th.pi.shot('aborted_auto_03_final.png')
        log('  nonwhite=%.4f  aborted_hit=%s' % (th.pi.nonwhite(img), bool(aborted_hit)))
    finally:
        log('[6] 还原 IME')
        set_ime(ORIG_IME)
        log('  终态前台 = %s' % th.pi.focused())
        with io.open(os.path.join(th.OUT, 't_aborted_auto.txt'), 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(LOG) + '\n')
        log('=== 结束 ===')


if __name__ == '__main__':
    main()
