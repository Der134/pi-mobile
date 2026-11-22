# -*- coding: utf-8 -*-
"""⑤ 第三次尝试：等「独立的 bash 卡片节点」出现（排除用户消息误匹配）后再点「停止本轮生成」。"""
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
LOG = os.path.join(OUT, 'final4.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
FG = "Call the bash tool right now with the command: sleep 300 . Reply only after it finishes."


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_f4.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_f4.png', p)
    pi.sh('rm', '/sdcard/_f4.png')


def texts(tag):
    for _ in range(3):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def card_nodes(ts):
    """真正的工具卡：文本恰为 'bash' 或 'bash\\n…'（用户消息则是整句英文）。"""
    return [t for t in ts if re.match(r'^bash(\n|$)', t) or re.match(r'^subagent(\n|$)', t)]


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
        if not type_send(FG, 'fg4'):
            log('输入失败'); return
        seen = None
        for i in range(25):
            time.sleep(3)
            ts = texts('q%02d' % i)
            cards = card_nodes(ts)
            streaming = any('停止本轮生成' in t for t in ts) or any('本轮进行中' in t for t in ts)
            if cards:
                seen = cards[0]
                log('轮询%02d 卡片=%r' % (i, [c[:60] for c in cards[:1]]))
                break
            if i % 4 == 0:
                log('轮询%02d 无卡片（stats=%r）' % (i, [t[:60] for t in ts if '轮 ·' in t][:1]))
        if not seen:
            log('未等到 bash 卡片'); shot('145_no_card3'); return
        # 卡片在，立即开面板停本轮
        if open_sheet('s4'):
            btn = s0.find(pi.dump('s4b'), '停止本轮生成', clickable=True)
            log('停止本轮生成=%s' % bool(btn))
            if btn:
                pi.tap(btn[0]['cx'], btn[0]['cy'], wait=2.5)
                log('已点停止本轮生成 @%s' % time.strftime('%H:%M:%S'))
        for k in range(8):
            time.sleep(3)
            ts = texts('a4_%d' % k)
            cards = card_nodes(ts)
            log('+%ds 卡片=%r' % ((k + 1) * 3, [c[:70] for c in cards[:1]]))
            if any('已中止' in c for c in cards):
                log('★ 工具卡显示「已中止」')
                shot('146_card_aborted')
                break
            if any('失败' in c for c in cards):
                log('⚠ 工具卡显示「失败」（覆盖未生效）')
                shot('147_card_failed')
                break
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== 第三次结束 ==')


if __name__ == '__main__':
    main()
