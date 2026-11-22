# -*- coding: utf-8 -*-
"""阶段 3 补验：团队页「停止」动作——运行中打开面板 → 点停止 → 校验中止。

唯一计费步骤（约 $0.01，且会被中途停止）。"""
import io
import os
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage3-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
LOG = os.path.join(OUT, 'stop.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
FX = '/storage/emulated/0/pi agent/default/fx4'
PROMPT = ("Use the scout agent to recon ./fx4 and the .pi/agents directory in read only mode. "
          "Read up to 6 files. Report each file MARKER string or async setting. Under 120 words.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_s4.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_s4.png', p)
    pi.sh('rm', '/sdcard/_s4.png')
    return p


def texts(tag):
    for i in range(3):
        try:
            return s0.texts(pi.dump('%s_%d' % (tag, i)))
        except Exception:
            time.sleep(2)
    return []


def open_sheet():
    for _ in range(3):
        x = pi.dump('s4_pill')
        for n in pi.nodes(x):
            d = (n.get('content-desc') or '') + (n.get('text') or '')
            if '智能体团队' in d and n.get('clickable') == 'true':
                pi.tap(n['cx'], n['cy'], wait=1.5)
                return True
        time.sleep(1)
    return False


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    pi.sh('mkdir', '-p', FX)
    tmp = os.path.join(os.environ.get('TEMP', '.'), 'fx4')
    os.makedirs(tmp, exist_ok=True)
    for n, body in (('m1.txt', 'FX4-MARKER-1\n'), ('m2.txt', 'FX4-MARKER-2\n'), ('m3.txt', 'FX4-MARKER-3\n')):
        with open(os.path.join(tmp, n), 'w', encoding='utf-8') as f:
            f.write(body)
        subprocess.run([pi.ADB, '-s', pi.SERIAL, 'push', os.path.join(tmp, n), FX + '/' + n],
                       capture_output=True, timeout=60)
    log('夹具已推')

    ok_ime = False
    stopped = False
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
        comp = [n for n in pi.nodes(pi.dump('s4_chat'))
                if (n.get('class') or '').endswith('EditText')]
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
        pi.sh('input', 'keyevent', '123')
        for _ in range(60):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
        time.sleep(0.6)
        val = [n.get('text') for n in pi.nodes(pi.dump('s4_typed'))
               if (n.get('class') or '').endswith('EditText')]
        log('字面 = %s' % any((v or '').strip() == PROMPT for v in val))
        if not any((v or '').strip() == PROMPT for v in val):
            return
        pi.sh('input', 'keyevent', '66')
        time.sleep(2)
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME); ok_ime = False

        # 立刻开面板找「运行中」行
        for attempt in range(10):
            time.sleep(2)
            if not open_sheet():
                log('胶囊未找到'); continue
            ts = texts('s4_sheet_%02d' % attempt)
            running = [t for t in ts if '运行中' in t]
            stop_btn = s0.find(pi.dump('s4_sheetbtn_%02d' % attempt), '停止', clickable=True)
            log('尝试%02d：运行中行=%d 停止按钮=%s' % (attempt, len(running), bool(stop_btn)))
            if running and stop_btn:
                shot('53_sheet_running')
                pi.tap(stop_btn[0]['cx'], stop_btn[0]['cy'], wait=2.5)
                stopped = True
                break
            # 没在跑就关掉面板等下一轮
            pi.sh('input', 'keyevent', '111')
            time.sleep(1)
        log('已点停止 = %s' % stopped)
        time.sleep(4)
        ts = texts('s4_after')
        log('停止后统计 = %r' % ([t for t in ts if '$' in t or 'tok' in t][:3],))
        log('停止后工具卡 = %r' % ([t[:100] for t in ts if 'subagent' in t.lower() or '中止' in t][:3],))
        log('停止后是否仍在生成 = %s' % any('停止生成' in t for t in ts))
        shot('54_after_stop')
    finally:
        if ok_ime:
            pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
            log('IME 兜底恢复')
        subprocess.run([pi.ADB, '-s', pi.SERIAL, 'shell', 'rm -rf "%s"' % FX],
                       capture_output=True, timeout=60)
        log('夹具已删')
    log('== 停止动作验证结束 ==')


if __name__ == '__main__':
    main()
