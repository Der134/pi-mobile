# -*- coding: utf-8 -*-
"""⑤ 「已中止」文案真机验证（第二次尝试）：强制 bash 长命令 → 面板「停止本轮生成」→ 看工具卡文案。"""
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
LOG = os.path.join(OUT, 'final3.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
FG = ("Call the bash tool right now with command: sleep 90 . Wait for the command to finish, "
      "then reply DONE. Do not reply before it finishes.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_f3.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_f3.png', p)
    pi.sh('rm', '/sdcard/_f3.png')


def texts(tag):
    for _ in range(3):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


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


def close_sheet():
    pi.sh('input', 'keyevent', '111')
    time.sleep(1.0)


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
        ts = texts('pre')
        log('当前模型 = %r' % ([t for t in ts if ' · ' in t and any(k in t for k in ('deepseek', 'opencode'))][:1],))
        if not type_send(FG, 'fg'):
            log('输入失败'); return
        running_seen = None
        for i in range(20):
            time.sleep(3)
            ts = texts('p%02d' % i)
            cards = [t for t in ts if t.startswith('bash') or 'bash' in t[:12]]
            log('轮询%02d 卡片=%r' % (i, [c[:70] for c in cards[:1]]))
            if cards:
                # 卡片在跑（有秒数或「运行中」）⇒ 立刻停止本轮
                running_seen = cards[0]
                if open_sheet('st'):
                    btn = s0.find(pi.dump('st2'), '停止本轮生成', clickable=True)
                    log('停止本轮生成按钮=%s' % bool(btn))
                    if btn:
                        pi.tap(btn[0]['cx'], btn[0]['cy'], wait=2.5)
                        log('已点停止本轮生成 @%s' % time.strftime('%H:%M:%S'))
                        break
                else:
                    log('面板未打开')
                    break
        if not running_seen:
            log('两次都未见 bash 卡片'); shot('143_no_card2'); return
        for k in range(8):
            time.sleep(3)
            ts = texts('after_%d' % k)
            cards = [t for t in ts if t.startswith('bash') or t.startswith('subagent')]
            abort = [c for c in cards if '已中止' in c]
            fail = [c for c in cards if '失败' in c]
            log('+%ds 卡片=%r 已中止=%s 失败=%s' % ((k + 1) * 3, [c[:70] for c in cards[:1]], bool(abort), bool(fail)))
            if abort:
                shot('144_aborted')
                break
        log('⑤ 已中止文案 = %s' % bool([c for c in texts('fin') if '已中止' in c]))
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== ⑤ 验证结束 ==')


if __name__ == '__main__':
    main()
