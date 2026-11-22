# -*- coding: utf-8 -*-
"""定位 input text 长串失败的具体触发字符/长度。"""
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

FLY = 'com.iflytek.inputmethod.miui/.FlyIME'

CASES = [
    ('L120 纯字母空格', ('word ' * 24).strip()),
    ('加句点', 'word word. word'),
    ('加斜杠', 'word ./scout-fixture'),
    ('加括号', 'word (read only)'),
    ('加单引号', "word file's"),
    ('加冒号', 'word npm:pi-subagents'),
    ('长纯字母 200', ('abcdefghij ' * 20).strip()),
]


def val():
    return [q.get('text') for q in pi.nodes(pi.dump('c'))
            if (q.get('class') or '').endswith('EditText')]


def clear_and_type(eds, text):
    pi.tap(eds[0]['cx'], eds[0]['cy'], wait=1.0)
    pi.sh('input', 'keyevent', '123')
    for _ in range(120):
        pi.sh('input', 'keyevent', 'KEYCODE_DEL')
    time.sleep(0.4)
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(1.2)
    return val()


def main():
    pi.keep_awake(True)
    pi.sh('am', 'force-stop', pi.PKG)
    time.sleep(2)
    pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
    time.sleep(6)
    pi.awake_foreground()
    pi.sh('ime', 'disable', FLY)
    time.sleep(1.5)
    s0.goto_rail('聊天')
    eds = [n for n in pi.nodes(pi.dump('c0')) if (n.get('class') or '').endswith('EditText')]
    print('编辑器 =', len(eds), flush=True)
    for label, text in CASES:
        got = clear_and_type(eds, text)
        g = (got[0] if got else '') or ''
        print('%-14s 期望 len=%3d 实得 len=%3d  一致=%s  实得=%r'
              % (label, len(text), len(g), g == text, g[:60]), flush=True)


if __name__ == '__main__':
    main()
