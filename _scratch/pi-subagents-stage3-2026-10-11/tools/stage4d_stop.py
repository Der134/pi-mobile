# -*- coding: utf-8 -*-
"""停止动作终验（v4）：以页面 streaming 为判据，面板「停止本轮生成」可达且真的停。"""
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
LOG = os.path.join(OUT, 'stop4.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
DOCS = '/data/user/0/com.pipocket.pipoc/files/pihome/npm/node_modules/pi-subagents/docs'
PROMPT = ("Use the scout agent to recon the directory " + DOCS +
          " in read only mode. Read 5 files and summarize each in one line. Under 150 words.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_s4d.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_s4d.png', p)
    pi.sh('rm', '/sdcard/_s4d.png')
    return p


def texts(tag):
    for i in range(3):
        try:
            return s0.texts(pi.dump('%s_%d' % (tag, i)))
        except Exception:
            time.sleep(1)
    return []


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
        comp = [n for n in pi.nodes(pi.dump('s4d_chat'))
                if (n.get('class') or '').endswith('EditText')]
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
        pi.sh('input', 'keyevent', '123')
        for _ in range(60):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
        time.sleep(0.6)
        val = [n.get('text') for n in pi.nodes(pi.dump('s4d_typed'))
               if (n.get('class') or '').endswith('EditText')]
        log('字面 = %s' % any((v or '').strip() == PROMPT for v in val))
        if not any((v or '').strip() == PROMPT for v in val):
            return
        pi.sh('input', 'keyevent', '66')
        time.sleep(1.2)
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME); ok_ime = False

        # ① 等 streaming（composer 上出现「停止生成」）
        streaming = False
        for i in range(30):
            ts = texts('s4d_wait_%02d' % i)
            if any('停止生成' in t for t in ts):
                streaming = True
                log('检测到 streaming（第 %d 次轮询）' % i)
                break
            time.sleep(1.0)
        if not streaming:
            log('未捕捉到 streaming'); return

        # ② 开面板点停止
        x = pi.dump('s4d_pill')
        pill = None
        for n in pi.nodes(x):
            d = (n.get('content-desc') or '') + (n.get('text') or '')
            if '智能体团队' in d and n.get('clickable') == 'true':
                pill = n
                break
        if not pill:
            log('胶囊未找到'); return
        pi.tap(pill['cx'], pill['cy'], wait=1.0)
        xs = pi.dump('s4d_sheet')
        ts = s0.texts(xs)
        log('面板含「本轮进行中」= %s' % any('本轮进行中' in t for t in ts))
        btn = s0.find(xs, '停止本轮生成', clickable=True)
        log('停止按钮 = %s' % bool(btn))
        shot('59_sheet_stop_button')
        if btn:
            pi.tap(btn[0]['cx'], btn[0]['cy'], wait=2.5)
            log('已点「停止本轮生成」')
            time.sleep(4)
            ts2 = texts('s4d_after')
            log('停止后仍在 streaming = %s' % any('停止生成' in t for t in ts2))
            log('停止后工具卡 = %r' % ([t[:90] for t in ts2 if t.startswith('subagent')][:2],))
            log('停止后统计 = %r' % ([t for t in ts2 if '$' in t or 'tok' in t][:3],))
            shot('60_after_stop')
    finally:
        if ok_ime:
            pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
            log('IME 兜底恢复')
    log('== 停止终验结束 ==')


if __name__ == '__main__':
    main()
