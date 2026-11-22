# -*- coding: utf-8 -*-
"""停止动作复验（v3，确定性时序）：聊天页先看到「运行中」的 subagent 卡，再开面板点停止。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage3-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
LOG = os.path.join(OUT, 'stop3.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
DOCS = '/data/user/0/com.pipocket.pipoc/files/pihome/npm/node_modules/pi-subagents/docs'
PROMPT = ("Use the scout agent to recon the directory " + DOCS +
          " in read only mode. Read 4 files and give one line each. Under 150 words.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_s4c.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_s4c.png', p)
    pi.sh('rm', '/sdcard/_s4c.png')
    return p


def texts(tag):
    for i in range(3):
        try:
            return s0.texts(pi.dump('%s_%d' % (tag, i)))
        except Exception:
            time.sleep(1)
    return []


def card_running(ts):
    """聊天页里 subagent 卡是否处于运行态（卡片文本是「subagent\n…」但不含终态词）。"""
    for t in ts:
        if not t.startswith('subagent'):
            continue
        if not any(k in t for k in ('成功', '失败', '中止')):
            return True
    return False


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    ok_ime = False
    try:
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(6)
        pi.awake_foreground()
        pi.sh('ime', 'disable', IME)
        ok_ime = True
        time.sleep(1.5)
        s0.goto_rail('聊天')
        comp = [n for n in pi.nodes(pi.dump('s4c_chat'))
                if (n.get('class') or '').endswith('EditText')]
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
        pi.sh('input', 'keyevent', '123')
        for _ in range(60):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
        time.sleep(0.6)
        val = [n.get('text') for n in pi.nodes(pi.dump('s4c_typed'))
               if (n.get('class') or '').endswith('EditText')]
        log('字面 = %s' % any((v or '').strip() == PROMPT for v in val))
        if not any((v or '').strip() == PROMPT for v in val):
            return
        pi.sh('input', 'keyevent', '66')
        time.sleep(1.5)
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME); ok_ime = False

        # ① 等聊天页出现「运行中」的 subagent 卡
        seen_running = False
        for i in range(40):
            ts = texts('s4c_wait_%02d' % i)
            if card_running(ts):
                seen_running = True
                log('检测到运行中的 subagent 卡（第 %d 次轮询）' % i)
                break
            terminal = [t for t in ts if t.startswith('subagent')]
            if terminal:
                log('卡已到终态，未捕捉到运行窗口：%r' % ([t[:60] for t in terminal[:1]],))
                break
            time.sleep(1.5)
        if not seen_running:
            return

        # ② 立刻开面板（快照在运行中）→ 找行内「停止」
        x = pi.dump('s4c_pill')
        pill = None
        for n in pi.nodes(x):
            d = (n.get('content-desc') or '') + (n.get('text') or '')
            if '智能体团队' in d and n.get('clickable') == 'true':
                pill = n
                break
        if not pill:
            log('胶囊未找到'); return
        pi.tap(pill['cx'], pill['cy'], wait=1.2)
        xs = pi.dump('s4c_sheet')
        ts = s0.texts(xs)
        rows = [t for t in ts if 'scout' in t]
        log('面板委派行 = %r' % ([r[:90] for r in rows[:2]],))
        stop = [n for n in s0.find(xs, '停止', clickable=True)
                if '运行中的行右侧' not in (n.get('content-desc') or '')]
        log('行内停止按钮 = %s' % bool(stop))
        shot('57_sheet_running')
        if stop:
            pi.tap(stop[0]['cx'], stop[0]['cy'], wait=2.5)
            log('已点「停止」')
            time.sleep(4)
            ts2 = texts('s4c_after')
            log('停止后卡状态 = %r' % ([t[:90] for t in ts2 if t.startswith('subagent')][:2],))
            log('停止后是否仍在生成 = %s' % any('停止生成' in t for t in ts2))
            log('停止后统计 = %r' % ([t for t in ts2 if '$' in t or 'tok' in t][:3],))
            shot('58_after_stop')
        else:
            log('面板内未见停止按钮')
    finally:
        if ok_ime:
            pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
            log('IME 兜底恢复')
    log('== 停止复验 v3 结束 ==')


if __name__ == '__main__':
    main()
