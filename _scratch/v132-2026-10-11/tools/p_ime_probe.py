# -*- coding: utf-8 -*-
"""手机：输入法探针 —— 换 SwiftKey 后 input text 是否原样进输入框（截图判据，零发送）。"""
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
SK = 'com.touchtype.swiftkey/com.touchtype.KeyboardService'


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def main():
    log('=== 输入法探针 %s ===' % time.strftime('%H:%M:%S'))
    log('前台 = %s' % ph.focused())
    if 'com.pipocket.pipoc' not in ph.focused():
        log('FAIL 安全门')
        return
    ph.sh('ime', 'set', SK)
    time.sleep(1.5)
    log('IME = %s' % ph.sh('settings', 'get', 'secure', 'default_input_method').strip())
    xml = ph.dump('probe_chat')
    comp = next((n for n in ph.nodes(xml) if 'EditText' in (n.get('class') or '')), None)
    if comp is None:
        log('FAIL: 无 composer')
        return
    ph.tap(comp['cx'], comp['cy'], 1.0)
    ph.sh('input', 'text', 'probe%Sascii%SABC%S123%Secho%Sok')
    time.sleep(1.5)
    img = ph.shot('ime_probe_swiftkey.png')
    log('shot=ime_probe_swiftkey.png nonwhite=%.4f' % ph.nonwhite(img))
    log('（判据：截图里输入框应逐字为 probe ascii ABC 123 echo ok）')
    with io.open(os.path.join(OUT, 'p_ime_probe.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')


if __name__ == '__main__':
    main()
