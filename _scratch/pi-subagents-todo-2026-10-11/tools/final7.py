# -*- coding: utf-8 -*-
"""⑤ 终验 v2：用「展开完整输出」定位工具卡 → 停本轮 → 截图目视徽标（已中止 / 执行失败）。"""
import io
import os
import re
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-todo-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
LOG = os.path.join(OUT, 'final7.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
SRC = '/data/user/0/com.pipocket.pipoc/files/pihome/npm/node_modules/pi-subagents/src'
PROMPT = ("Use the subagent tool with agent scout and async false. The task for the scout is exactly this: "
          "run the bash command sleep 300 and then reply DONE. Wait for the scout before replying.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_f7.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_f7.png', p)
    pi.sh('rm', '/sdcard/_f7.png')


def nodes(tag):
    for _ in range(3):
        try:
            return pi.nodes(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def has_card(ns):
    for n in ns:
        d = (n.get('content-desc') or '')
        if '展开完整输出' in d or '收起完整输出' in d:
            return d[:40]
    return None


def open_sheet(tag):
    for _ in range(3):
        for n in nodes(tag + '_pill'):
            d = (n.get('content-desc') or '') + (n.get('text') or '')
            if '智能体团队' in d and n.get('clickable') == 'true':
                pi.tap(n['cx'], n['cy'], wait=1.3)
                return True
        time.sleep(1)
    return False


def switch_model(want='deepseek/deepseek-flash'):
    s0.goto_rail('聊天')
    chip = None
    for n in nodes('m7chip'):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if n.get('clickable') == 'true' and ' · ' in d and any(k in d for k in ('deepseek', 'opencode')):
            chip = n
            break
    if not chip:
        return False
    cur = (chip.get('content-desc') or chip.get('text'))[:40]
    if want.split('/')[-1] in cur:
        log('模型 = %r' % cur); return True
    pi.tap(chip['cx'], chip['cy'], wait=2.0)
    for n in nodes('m7list'):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if d.startswith(want):
            pi.tap(n['cx'], n['cy'], wait=2.5)
            time.sleep(1.5)
            log('已切模型')
            return True
    return False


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
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(7)
        pi.awake_foreground()
        switch_model()
        if not type_send(PROMPT, 'send7'):
            log('输入失败'); return
        card = None
        for i in range(20):
            time.sleep(3)
            card = has_card(nodes('c7_%02d' % i))
            if card:
                log('轮询%02d 卡片=%r' % (i, card))
                break
            if i % 4 == 0:
                log('轮询%02d 未见卡片' % i)
        if not card:
            log('未出现卡片'); shot('170_no_card'); return
        shot('171_card_running')
        if open_sheet('st7'):
            btn = s0.find(pi.dump('st7b'), '停止本轮生成', clickable=True)
            log('停止本轮生成=%s' % bool(btn))
            if btn:
                pi.tap(btn[0]['cx'], btn[0]['cy'], wait=2.5)
                log('已点停止本轮生成 @%s' % time.strftime('%H:%M:%S'))
        time.sleep(4)
        shot('172_after_stop_4s')
        time.sleep(6)
        shot('173_after_stop_10s')
        log('截图已存：171（运行中）/ 172（+4s）/ 173（+10s）——徽标需目视复核')
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== ⑤ 终验 v2 结束 ==')


if __name__ == '__main__':
    main()
