# -*- coding: utf-8 -*-
"""平板：A25 真机验证 + ① 闭环 —— 执行期出现「运行中」卡 → 点停止 → 卡变「已中止 + 耗时」。

输出：<OUT>/t_a25_verify.txt + shots/a25_*.png
"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\v133-2026-10-12'
pi.SHOTS = os.path.join(OUT, 'shots')
os.makedirs(pi.SHOTS, exist_ok=True)
LOG = []
ORIG_IME = 'com.iflytek.inputmethod.miui/.FlyIME'
EN_IME = 'com.snapchat.android/com.snap.keyboard.lib.SnapKeyboardIME'


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def set_ime(ime):
    pi.sh('ime', 'set', ime)
    time.sleep(1.5)
    return pi.sh('settings', 'get', 'secure', 'default_input_method').strip()


def tap_rail(label, wait=2.0):
    xml = pi.dump('a25_nav_%s' % label)
    for n in pi.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            pi.tap(n['cx'], n['cy'], wait)
            return True
    return False


def cards(xml):
    out = []
    for n in pi.nodes(xml):
        blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
        flat = blob.replace('\n', ' | ')
        if 'bash' in blob and 'tool to run' not in blob and not flat.startswith('Use'):
            out.append((n, flat[:170]))
    return out


def stop_key(xml):
    for n in pi.nodes(xml):
        if n.get('clickable') != 'true':
            continue
        blob = (n.get('content-desc') or '') + (n.get('text') or '')
        if (('停止' in blob) or ('中止' in blob)) and '已中止' not in blob:
            return n, blob.replace('\n', ' | ')[:40]
    return None, ''


def main():
    log('=== A25 真机验证（sleep 20 + 中途停止）%s ===' % time.strftime('%H:%M:%S'))
    log('前台 = %s' % pi.focused())
    if 'com.pipocket.pipoc' not in pi.focused():
        log('FAIL 安全门：前台非 PiPocket ⇒ 零输入退出')
        return
    try:
        log('IME = %s' % set_ime(EN_IME))
        tap_rail('聊天')
        xml = pi.dump('a25_chat')
        comp = next((n for n in pi.nodes(xml) if 'EditText' in (n.get('class') or '')), None)
        if comp is None:
            log('FAIL: 无 composer')
            return
        pi.tap(comp['cx'], comp['cy'], 1.0)
        pi.sh('input', 'text', 'Use%sthe%sbash%stool%sto%srun:%ssleep%s20')
        time.sleep(1.2)
        d = pi.dump('a25_typed')
        send = next((n for n in pi.nodes(d) if n.get('clickable') == 'true'
                     and '发送' in ((n.get('content-desc') or '') + (n.get('text') or ''))), None)
        if send is None:
            log('FAIL: 无发送键')
            return
        pi.tap(send['cx'], send['cy'], 1.0)
        log('已发送；等「运行中」卡出现（= A25 判据一）')
        t0 = time.time()
        run_at = None
        while time.time() - t0 < 45:
            el = time.time() - t0
            if el > 3:
                pi.swipe(1430, 2400, 1430, 1600, 250, 0.4)
            xml = pi.dump('a25_poll')
            cs = cards(xml)
            if cs:
                log('t=%.1fs 工具卡 = %r' % (el, cs[-1][1]))
            for n, flat in cs:
                if '运行中' in flat and run_at is None:
                    run_at = el
                    pi.shot('a25_running_card.png')
                    log('t=%.1fs 【运行中卡首现】%r ⇒ 截图 a25_running_card.png' % (el, flat))
            if run_at is not None and el - run_at >= 2.5:
                sk, txt = stop_key(xml)
                if sk is not None:
                    log('t=%.1fs 执行中点停止 %r' % (el, txt))
                    pi.tap(sk['cx'], sk['cy'], 1.0)
                    break
                log('t=%.1fs 运行中卡在，但当前屏无停止键（继续找）' % el)
            time.sleep(1.0)
        log('运行中卡首现 = %s（A25 判据一）' % ('YES' if run_at is not None else 'NO'))
        # 等「已中止」
        hit = None
        t1 = time.time()
        while time.time() - t1 < 40:
            xml = pi.dump('a25_after')
            for n, flat in cards(xml):
                if '已中止' in flat:
                    hit = flat
                    pi.shot('a25_aborted_card.png')
                    log('t=%.1fs 【已中止卡】%r ⇒ 截图 a25_aborted_card.png' % (time.time() - t1, flat))
                    break
            if hit:
                break
            time.sleep(1.0)
        log('已中止卡捕获 = %s（① 判据）' % bool(hit))
        for n, flat in cards(pi.dump('a25_final')):
            log('  终态卡 = %r' % flat)
        img = pi.shot('a25_final.png')
        log('终态截图 nonwhite=%.4f' % pi.nonwhite(img))
    finally:
        log('IME 还原 = %s' % set_ime(ORIG_IME))
        log('终态前台 = %s' % pi.focused())
        with io.open(os.path.join(OUT, 't_a25_verify.txt'), 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(LOG) + '\n')
        log('=== 结束 ===')


if __name__ == '__main__':
    main()
