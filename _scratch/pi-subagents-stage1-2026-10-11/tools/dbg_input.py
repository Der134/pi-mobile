# -*- coding: utf-8 -*-
"""调试：长串 input text 为何不落字（分步）。"""
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

FLY = 'com.iflytek.inputmethod.miui/.FlyIME'
PROMPT = ("Use the scout subagent to inspect ./scout-fixture (read only, at most 3 files). "
          "Report each file's MARKER string and one one-line summary. Under 120 words.")


def val(tag):
    return [q.get('text') for q in pi.nodes(pi.dump(tag))
            if (q.get('class') or '').endswith('EditText')]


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
    eds = [n for n in pi.nodes(pi.dump('p0')) if (n.get('class') or '').endswith('EditText')]
    print('初始 =', val('p0'), flush=True)
    pi.tap(eds[0]['cx'], eds[0]['cy'], wait=1.2)
    pi.sh('input', 'text', 'abc')
    time.sleep(1)
    print('短串后 =', val('p1'), flush=True)
    pi.sh('input', 'text', '%sdef')
    time.sleep(1)
    print('加空格串后 =', val('p2'), flush=True)
    pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
    time.sleep(1.5)
    v = val('p3')
    print('长串后 len =', [len(x or '') for x in v], flush=True)
    print('长串内容 =', [(x or '')[:220] for x in v], flush=True)


if __name__ == '__main__':
    main()
