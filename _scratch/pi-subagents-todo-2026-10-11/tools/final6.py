# -*- coding: utf-8 -*-
"""⑤ 终验：强制**同步**委派（async:false）造出运行中的 subagent 工具卡 → 面板「停止本轮生成」→ 徽标应为「已中止」。"""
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
LOG = os.path.join(OUT, 'final6.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
SRC = '/data/user/0/com.pipocket.pipoc/files/pihome/npm/node_modules/pi-subagents/src'
PROMPT = ("Use the subagent tool with agent scout and async false to read 30 files "
          "under " + SRC + " in read only mode, one line per file. Wait for it to finish before replying.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_f6.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_f6.png', p)
    pi.sh('rm', '/sdcard/_f6.png')


def texts(tag):
    for _ in range(3):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def badges(ts):
    return [t for t in ts if t.strip() == '已中止' or t.startswith('执行失败') or t.startswith('执行成功')]


def cards(ts):
    return [t for t in ts if re.match(r'^subagent(\n|$)', t) or re.match(r'^bash(\n|$)', t)]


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


def switch_model(want='deepseek/deepseek-flash'):
    s0.goto_rail('聊天')
    chip = None
    for n in pi.nodes(pi.dump('m6chip')):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if n.get('clickable') == 'true' and ' · ' in d and any(k in d for k in ('deepseek', 'opencode')):
            chip = n
            break
    if not chip:
        return False
    cur = (chip.get('content-desc') or chip.get('text'))[:40]
    if want.split('/')[-1] in cur:
        log('模型已是 %r' % cur)
        return True
    pi.tap(chip['cx'], chip['cy'], wait=2.0)
    for n in pi.nodes(pi.dump('m6list')):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if d.startswith(want):
            pi.tap(n['cx'], n['cy'], wait=2.5)
            time.sleep(1.5)
            log('已切模型 = %r' % ([t for t in texts('m6after') if ' · ' in t and 'deepseek' in t][:1],))
            return True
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
        switch_model()
        if not type_send(PROMPT, 'send6'):
            log('输入失败'); return
        live_card = False
        for i in range(20):
            time.sleep(3)
            ts = texts('w6_%02d' % i)
            c, b = cards(ts), badges(ts)
            log('轮询%02d 卡片=%r 徽标=%r' % (i, [x[:40] for x in c[:1]], [x[:30] for x in b[:2]]))
            if c:
                live_card = True
                break
            if i % 4 == 0 and not c:
                log('   stats=%r' % ([t[:40] for t in ts if '轮 ·' in t][:1],))
        if not live_card:
            log('未出现工具卡'); shot('160_no_card'); return
        # 卡片在（同步委派进行中）⇒ 立刻停止本轮
        if open_sheet('st6'):
            btn = s0.find(pi.dump('st6b'), '停止本轮生成', clickable=True)
            log('停止本轮生成=%s' % bool(btn))
            if btn:
                pi.tap(btn[0]['cx'], btn[0]['cy'], wait=2.5)
                log('已点停止本轮生成 @%s' % time.strftime('%H:%M:%S'))
        else:
            log('面板未打开')
        for k in range(10):
            time.sleep(3)
            ts = texts('a6_%d' % k)
            c, b = cards(ts), badges(ts)
            log('+%ds 卡片=%r 徽标=%r' % ((k + 1) * 3, [x[:40] for x in c[:1]], [x[:30] for x in b[:2]]))
            if any(x.strip() == '已中止' for x in b):
                log('★ 徽标 = 已中止（覆盖生效）')
                shot('161_badge_aborted')
                break
            if any(x.startswith('执行失败') for x in b):
                log('⚠ 徽标 = 执行失败（覆盖未生效）')
                shot('162_badge_failed')
                break
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== ⑤ 终验结束 ==')


if __name__ == '__main__':
    main()
