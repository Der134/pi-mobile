# -*- coding: utf-8 -*-
"""手机：全大写 ASCII 是否能绕开中文 IME 转换（零成本，只输入+截图，不发送）。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\phone-closeout-2026-10-10\tools')
import ph  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\v136-2026-10-12'
ph.OUT = OUT
ph.SHOTS = os.path.join(OUT, 'shots_phone')
os.makedirs(ph.SHOTS, exist_ok=True)
LOG = []


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def main():
    log('=== 手机大写输入探针 %s ===' % time.strftime('%H:%M:%S'))
    log('前台 = %s' % ph.focused())
    if 'com.pipocket.pipoc' not in ph.focused():
        log('FAIL 安全门')
        return
    xml = ph.dump('up_chat')
    comp = next((n for n in ph.nodes(xml) if 'EditText' in (n.get('class') or '')), None)
    if comp is None:
        log('FAIL: 无 composer')
        return
    ph.tap(comp['cx'], comp['cy'], 1.0)
    ph.sh('input', 'text', 'RUN%SBASH%SSLEEP%S20')
    time.sleep(1.5)
    img = ph.shot('upper_probe.png')
    log('shot=upper_probe.png nonwhite=%.4f（判据：输入框应逐字为 RUN BASH SLEEP 20）' % ph.nonwhite(img))
    log('IME = %s' % ph.sh('settings', 'get', 'secure', 'default_input_method').strip())
    with io.open(os.path.join(OUT, 'p_upper_probe.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')


if __name__ == '__main__':
    main()
