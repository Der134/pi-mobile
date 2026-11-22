# -*- coding: utf-8 -*-
"""⑤ 第四次尝试（最可靠场景）：父轮调用 bg_wait 等后台运行 ⇒ 卡片持续运行中 ⇒ 停本轮 ⇒ 看卡片是否「已中止」。"""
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
LOG = os.path.join(OUT, 'final5.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
PROMPT = ("Start a background scout run whose task is exactly this: run the bash command sleep 120 "
          "and then reply DONE. Then call bg_wait for that run and tell me the result. "
          "Do wait for it with bg_wait.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_f5.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_f5.png', p)
    pi.sh('rm', '/sdcard/_f5.png')


def texts(tag):
    for _ in range(3):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


TOOLS = ('bash', 'subagent', 'bg_wait', 'read', 'edit', 'write', 'grep')


def card_nodes(ts):
    """工具卡：文本以工具名开头且带换行（用户消息是整句英文，不会这样开头）。"""
    out = []
    for t in ts:
        m = re.match(r'^([a-z_]+)(\n|$)', t)
        if m and m.group(1) in TOOLS:
            out.append(t)
    return out


def open_sheet(tag):
    for _ in range(3):
        try:
            x = pi.dump(tag + '_pill')
        except Exception:
            time.sleep(1)
            continue
        for n in pi.nodes(x):
            d = (n.get('content-desc') or '') + (n.get('text') or '')
            if '智能体团队' in d and n.get('clickable') == 'true':
                pi.tap(n['cx'], n['cy'], wait=1.3)
                return True
        time.sleep(1)
    return False


def type_send(text, tag):
    try:
        pi.sh('ime', 'disable', IME)
        time.sleep(1.2)
        s0.goto_rail('聊天')
        comp = [n for n in pi.nodes(pi.dump(tag + '_c')) if (n.get('class') or '').endswith('EditText')]
        if not comp:
            log('composer 不可达'); return False
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.0)
        pi.sh('input', 'keyevent', '123')
        for _ in range(90):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'text', text.replace(' ', '%s'))
        time.sleep(0.6)
        val = [n.get('text') for n in pi.nodes(pi.dump(tag + '_t'))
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
        ts = texts('m5')
        log('模型 = %r' % ([t for t in ts if ' · ' in t and 'deepseek' in t][:1],))
        if not type_send(PROMPT, 'f5'):
            log('输入失败'); return
        seen = None
        for i in range(25):
            time.sleep(3)
            ts = texts('r5_%02d' % i)
            cards = card_nodes(ts)
            if i % 3 == 0:
                log('轮询%02d 卡片=%r stats=%r' % (i, [c[:50] for c in cards[:2]],
                                                  [t[:40] for t in ts if '轮 ·' in t][:1]))
            if cards:
                seen = cards
                break
        if not seen:
            log('未等到工具卡'); shot('150_no_card'); return
        log('卡片出现：%r' % ([c[:60] for c in seen[:2]],))
        if open_sheet('s5'):
            btn = s0.find(pi.dump('s5b'), '停止本轮生成', clickable=True)
            log('停止本轮生成=%s' % bool(btn))
            if btn:
                pi.tap(btn[0]['cx'], btn[0]['cy'], wait=2.5)
                log('已点停止本轮生成 @%s' % time.strftime('%H:%M:%S'))
        for k in range(8):
            time.sleep(3)
            ts = texts('d5_%d' % k)
            cards = card_nodes(ts)
            log('+%ds 卡片=%r' % ((k + 1) * 3, [c[:80] for c in cards[:2]]))
            if any('已中止' in c for c in cards):
                log('★ 工具卡显示「已中止」（覆盖生效）')
                shot('151_card_aborted')
                break
            if any('失败' in c for c in cards):
                log('⚠ 工具卡显示「失败」（覆盖未生效）')
                shot('152_card_failed')
                break
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== 第四次结束 ==')


if __name__ == '__main__':
    main()
