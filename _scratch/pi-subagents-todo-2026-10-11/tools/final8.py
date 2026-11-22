# -*- coding: utf-8 -*-
"""⑤ 终验 v3：bash sleep 120 的第一张卡（用「展开完整输出」定位）存活时停本轮 → 截图看徽标。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-todo-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
LOG = os.path.join(OUT, 'final8.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
PROMPT = "Call the bash tool right now with the command sleep 120 . Then reply DONE."


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_f8.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_f8.png', p)
    pi.sh('rm', '/sdcard/_f8.png')


def nodes(tag):
    for _ in range(3):
        try:
            return pi.nodes(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def card_desc(ns):
    for n in ns:
        d = (n.get('content-desc') or '')
        if '展开完整输出' in d or '收起完整输出' in d:
            return d[:40]
    return None


def streaming(ns):
    return any('停止生成' in ((n.get('content-desc') or '') + (n.get('text') or '')) for n in ns)


def type_send(text, tag):
    try:
        pi.sh('ime', 'disable', IME)
        time.sleep(1.2)
        s0.goto_rail('聊天')
        comp = [n for n in nodes(tag + '_c') if (n.get('class') or '').endswith('EditText')]
        if not comp:
            log('composer 不可达'); return False
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.0)
        pi.sh('input', 'keyevent', '123')
        for _ in range(90):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'text', text.replace(' ', '%s'))
        time.sleep(0.6)
        val = [n.get('text') for n in nodes(tag + '_t')
               if (n.get('class') or '').endswith('EditText')]
        if not any((v or '').strip() == text for v in val):
            log('字面不符：%r' % (val[:1],)); return False
        pi.sh('input', 'keyevent', '66')
        time.sleep(2)
        return True
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    try:
        s0.goto_rail('聊天')
        if not type_send(PROMPT, 's8'):
            log('输入失败'); return
        found = False
        for i in range(25):
            time.sleep(3)
            ns = nodes('c8_%02d' % i)
            card, stream = card_desc(ns), streaming(ns)
            if i % 3 == 0 or card:
                log('轮询%02d 卡片=%r streaming=%s' % (i, card, stream))
            if card and stream:
                found = True
                break
        if not found:
            log('未拿到「卡片 + streaming」同时成立的窗口'); shot('190_no_window'); return
        log('★ 命中窗口：卡片在且 streaming')
        shot('191_card_live')
        # 面板停本轮
        opened = False
        for n in nodes('pill8'):
            d = (n.get('content-desc') or '') + (n.get('text') or '')
            if '智能体团队' in d and n.get('clickable') == 'true':
                pi.tap(n['cx'], n['cy'], wait=1.5)
                opened = True
                break
        log('面板打开=%s' % opened)
        if opened:
            btn = s0.find(pi.dump('p8'), '停止本轮生成', clickable=True)
            log('停止本轮生成=%s' % bool(btn))
            if btn:
                pi.tap(btn[0]['cx'], btn[0]['cy'], wait=2.5)
                log('已点停止 @%s' % time.strftime('%H:%M:%S'))
        time.sleep(4)
        shot('192_after_stop_4s')
        time.sleep(8)
        shot('193_after_stop_12s')
        log('截图 191/192/193 已存（徽标目视复核）')
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== ⑤ 终验 v3 结束 ==')


if __name__ == '__main__':
    main()
