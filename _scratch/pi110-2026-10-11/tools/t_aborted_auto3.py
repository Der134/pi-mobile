# -*- coding: utf-8 -*-
"""补验③：等 **工具卡（desc 以 bash 开头）** 出现后再点停止 ⇒ 抓工具卡「已中止」+ 其耗时。"""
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
ORIG_IME = 'com.iflytek.inputmethod.miui/.FlyIME'
EN_IME = 'com.snapchat.android/com.snap.keyboard.lib.SnapKeyboardIME'


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def set_ime(ime):
    th.pi.sh('ime', 'set', ime)
    time.sleep(1.5)
    return th.pi.sh('settings', 'get', 'secure', 'default_input_method').strip()


def tap_rail(label, wait=2.0):
    xml = th.pi.dump('a3_nav_%s' % label)
    for n in th.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            th.tap(n, wait)
            return True
    return False


def main():
    log('=== 补验③ 工具卡运行中再停止 %s ===' % time.strftime('%H:%M:%S'))
    log('foreground = %s' % th.assert_fg('a3'))
    try:
        set_ime(EN_IME)
        tap_rail('聊天')
        xml = th.pi.dump('a3_chat')
        comp = next((n for n in th.nodes(xml) if 'EditText' in (n.get('class') or '')), None)
        if comp is None:
            log('FAIL: 无输入框')
            return
        th.pi.tap(comp['cx'], comp['cy'], 1.0)
        th.pi.sh('input', 'text', 'Use%sthe%sbash%stool%sto%srun:%ssleep%s30')
        time.sleep(1.0)
        d = th.pi.dump('a3_typed')
        send = next((n for n in th.nodes(d)
                     if n.get('clickable') == 'true' and '发送' in ((n.get('content-desc') or '') + (n.get('text') or ''))), None)
        if send is None:
            log('FAIL: 无发送键')
            return
        th.pi.tap(send['cx'], send['cy'], 0.8)
        log('  已发送，等工具卡（desc 以 bash 开头）…')
        card = None
        t0 = time.time()
        while time.time() - t0 < 45:
            xml = th.pi.dump('a3_poll')
            for n in th.nodes(xml):
                blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
                if blob.startswith('bash'):
                    card = (n, blob.replace('\n', ' | '))
                    break
            if card:
                log('  t=%.1fs 工具卡 = %r' % (time.time() - t0, card[1][:120]))
                break
            time.sleep(0.8)
        if card is None:
            log('  [warn] 45s 未见工具卡')
        else:
            time.sleep(1.5)
            xml = th.pi.dump('a3_stop')
            stop = next((n for n in th.nodes(xml) if n.get('clickable') == 'true'
                         and ('停止' in ((n.get('content-desc') or '') + (n.get('text') or ''))
                              or '中止' in ((n.get('content-desc') or '') + (n.get('text') or '')))), None)
            if stop is None:
                log('  [warn] 未找到停止键')
            else:
                log('  点停止 box=%s' % (stop['box'],))
                th.pi.tap(stop['cx'], stop['cy'], 0.8)
        hit = None
        t1 = time.time()
        while time.time() - t1 < 40:
            xml = th.pi.dump('a3_after')
            for n in th.nodes(xml):
                blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
                if blob.startswith('bash') and '已中止' in blob:
                    hit = blob.replace('\n', ' | ')
                    log('  t=%.1fs 工具卡已中止 = %r' % (time.time() - t1, hit[:160]))
                    th.pi.shot('aborted_auto3_02_toolcard_aborted.png')
                    break
            if hit:
                break
            time.sleep(1.0)
        img = th.pi.shot('aborted_auto3_03_final.png')
        log('  final nonwhite=%.4f toolcard_aborted=%s' % (th.pi.nonwhite(img), bool(hit)))
        for n in th.nodes(th.pi.dump('a3_final')):
            blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
            if blob.startswith('bash') or '已中止' in blob:
                log('    %s %r' % (n['box'], blob.replace('\n', ' | ')[:170]))
    finally:
        log('  IME 还原 = %s' % set_ime(ORIG_IME))
        with io.open(os.path.join(th.OUT, 't_aborted_auto3.txt'), 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(LOG) + '\n')
        log('=== 结束 ===')


if __name__ == '__main__':
    main()
