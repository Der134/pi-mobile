# -*- coding: utf-8 -*-
"""平板：停止后毫秒级时序诊断 —— 卡片是即时消失，还是先变「已中止」后被吞。"""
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
ORIG = 'com.iflytek.inputmethod.miui/.FlyIME'
EN = 'com.snapchat.android/com.snap.keyboard.lib.SnapKeyboardIME'


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def cards(xml):
    out = []
    for n in pi.nodes(xml):
        blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
        flat = blob.replace('\n', ' | ')
        if 'bash' in blob and 'tool to run' not in blob and not flat.startswith('Use'):
            out.append(flat[:150])
    return out


def stop_key(xml):
    for n in pi.nodes(xml):
        if n.get('clickable') != 'true':
            continue
        blob = (n.get('content-desc') or '') + (n.get('text') or '')
        if ('停止' in blob or '中止' in blob) and '已中止' not in blob:
            return n
    return None


def main():
    log('=== 停止时序诊断 %s ===' % time.strftime('%H:%M:%S'))
    if 'com.pipocket.pipoc' not in pi.focused():
        log('FAIL 安全门')
        return
    try:
        pi.sh('ime', 'set', EN)
        time.sleep(1.5)
        xml = pi.dump('sw_nav')
        for n in pi.nodes(xml):
            if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == '聊天':
                pi.tap(n['cx'], n['cy'], 2.0)
                break
        xml = pi.dump('sw_chat')
        comp = next((n for n in pi.nodes(xml) if 'EditText' in (n.get('class') or '')), None)
        pi.tap(comp['cx'], comp['cy'], 1.0)
        pi.sh('input', 'text', 'Use%sthe%sbash%stool%sto%srun:%ssleep%s30')
        time.sleep(1.0)
        d = pi.dump('sw_typed')
        snd = next((n for n in pi.nodes(d) if n.get('clickable') == 'true'
                    and '发送' in ((n.get('content-desc') or '') + (n.get('text') or ''))), None)
        pi.tap(snd['cx'], snd['cy'], 1.0)
        t0 = time.time()
        sk = None
        while time.time() - t0 < 40:
            xml = pi.dump('sw_poll')
            cs = cards(xml)
            if cs and '运行中' in cs[-1]:
                sk = stop_key(xml)
                if sk is not None:
                    log('t=%.1fs 运行中卡 = %r ⇒ 点停止' % (time.time() - t0, cs[-1]))
                    break
            time.sleep(0.9)
        if sk is None:
            log('FAIL: 未达可停止状态')
            return
        pi.tap(sk['cx'], sk['cy'], 0.2)
        t1 = time.time()
        for i in range(14):
            xml = pi.dump('sw_%d' % i)
            log('停止后 +%.1fs 卡 = %r' % (time.time() - t1, cards(xml)))
            if i in (0, 3, 8):
                pi.shot('stop_seq_%d.png' % i)
            time.sleep(0.9)
    finally:
        log('IME 还原 = %s' % pi.sh('settings', 'get', 'secure', 'default_input_method').strip())
        pi.sh('ime', 'set', ORIG)
        time.sleep(1.0)
        log('IME = %s' % pi.sh('settings', 'get', 'secure', 'default_input_method').strip())
        with io.open(os.path.join(OUT, 't_stopwatch.txt'), 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(LOG) + '\n')


if __name__ == '__main__':
    main()
