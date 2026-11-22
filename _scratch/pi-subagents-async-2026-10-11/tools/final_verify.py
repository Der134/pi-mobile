# -*- coding: utf-8 -*-
"""后台/异步子代理**固化后**终验（v1.2.42，无任何脚手架）：
① 引擎重启（App 负责建 node 垫片 + PATH）→ ② `/asynccheck` 自证 → ③ 真后台委派（计费）
→ ④ 团队页「后台运行」区 → ⑤ 若捕捉到运行中，点「停止」。
"""
import io
import os
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-async-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
os.makedirs(SHOTS, exist_ok=True)
LOG = os.path.join(OUT, 'final_verify.txt')
WS = '/storage/emulated/0/pi agent/default'
FX = WS + '/fx7'
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
CHECK_EXT = os.path.join(OUT, 'probe', 'asynccheck.js')
PROMPT = ("Start a background scout run on ./fx7 in read only mode. Read the 2 files and report each "
          "MARKER string. Wait for the background run to finish, then give me the markers. Under 70 words.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_fin.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_fin.png', p)
    pi.sh('rm', '/sdcard/_fin.png')
    return p


def texts(tag):
    for _ in range(4):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(2)
    return []


def engine_restart(tag):
    s0.goto_rail('引擎')
    x = pi.dump(tag + '_0')
    stop = s0.find(x, '停止引擎', clickable=True)
    if stop:
        pi.tap(stop[0]['cx'], stop[0]['cy'], wait=2.0)
        for _ in range(20):
            time.sleep(1.5)
            if any('引擎已停止' in t for t in texts(tag + '_stop')):
                break
    x = pi.dump(tag + '_1')
    b = s0.find(x, '启动引擎', clickable=True) or s0.find(x, '强制重启', clickable=True)
    if b:
        pi.tap(b[0]['cx'], b[0]['cy'], wait=2.0)
    for _ in range(60):
        time.sleep(2)
        if any('运行中' in t and '前台 Service' in t for t in texts(tag + '_run')):
            card = [t for t in texts(tag + '_card') if '扩展' in t and '×' in t]
            log('%s 引擎运行中；扩展卡=%r' % (tag, [c[:100] for c in card[:1]]))
            return True
    log('%s 引擎未起来' % tag)
    return False


def send_text(text, tag):
    """输入并发送（含 IME 配方与字面复读）。"""
    ime_off = False
    try:
        pi.sh('ime', 'disable', IME)
        ime_off = True
        time.sleep(1.5)
        s0.goto_rail('聊天')
        comp = [n for n in pi.nodes(pi.dump(tag + '_chat'))
                if (n.get('class') or '').endswith('EditText')]
        if not comp:
            log('composer 未找到'); return False
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
        pi.sh('input', 'keyevent', '123')
        for _ in range(60):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'text', text.replace(' ', '%s'))
        time.sleep(0.6)
        val = [n.get('text') for n in pi.nodes(pi.dump(tag + '_typed'))
               if (n.get('class') or '').endswith('EditText')]
        ok = any((v or '').strip() == text for v in val)
        log('%s 字面=%s' % (tag, ok))
        if not ok:
            return False
        pi.sh('input', 'keyevent', '66')
        time.sleep(2)
        return True
    finally:
        if ime_off:
            pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    # 夹具 + 自证扩展
    pi.sh('mkdir', '-p', '"%s"' % FX)
    tmp = os.path.join(os.environ.get('TEMP', '.'), 'fx7')
    os.makedirs(tmp, exist_ok=True)
    for n, body in (('bg1.txt', 'FX7-MARKER-BG-ONE-7171\n'), ('bg2.txt', 'FX7-MARKER-BG-TWO-8282\n')):
        with open(os.path.join(tmp, n), 'w', encoding='utf-8') as f:
            f.write(body)
        subprocess.run([pi.ADB, '-s', pi.SERIAL, 'push', os.path.join(tmp, n), '%s/%s' % (FX, n)],
                       capture_output=True, timeout=60)
    pi.sh('mkdir', '-p', '"%s/.pi/extensions"' % WS)
    subprocess.run([pi.ADB, '-s', pi.SERIAL, 'push', CHECK_EXT, '%s/.pi/extensions/asynccheck.js' % WS],
                   capture_output=True, timeout=60)
    log('夹具+自证扩展已就位')

    try:
        # ⓿ 先拉起 App（安装 APK 会把应用杀掉）
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(7)
        pi.awake_foreground()
        log('App 已拉起')
        # ① 重启引擎（App 固化生效）
        if not engine_restart('fin'):
            return
        # ② 自证：PATH + 垫片 + resolveNodeExecutable
        if send_text('/asynccheck', 'chk'):
            time.sleep(8)
            rpt = pi.sh('cat', '"%s/_asynccheck.json"' % WS)
            log('asynccheck = %s' % rpt.strip()[:600])
        # ③ 真后台委派
        if not send_text(PROMPT, 'run'):
            return
        for i in range(40):
            time.sleep(10)
            ts = texts('fin_wait_%02d' % i)
            marks = [t for t in ts if 'FX7-MARKER' in t]
            tools = [t for t in ts if t.lower().startswith(('subagent', 'bg_wait'))]
            log('轮询%02d tools=%r marks=%d' % (i, [t[:60] for t in tools[:2]], len(marks)))
            if marks:
                break
        ts = texts('fin_after')
        log('工具卡 = %r' % ([t[:110] for t in ts if t.lower().startswith(('subagent', 'bg_wait'))][:3],))
        log('标记 = %r' % ([m[:80] for m in ts if 'FX7-MARKER' in m][:3],))
        log('统计 = %r' % ([t for t in ts if '$' in t or 'tok' in t][:3],))
        shot('80_async_done')

        # ④ 团队页：后台运行区
        pill = None
        x = pi.dump('fin_pill')
        for n in pi.nodes(x):
            d = (n.get('content-desc') or '') + (n.get('text') or '')
            if '智能体团队' in d and n.get('clickable') == 'true':
                pill = n
                break
        if pill:
            pi.tap(pill['cx'], pill['cy'], wait=1.5)
            ts = texts('fin_sheet')
            async_rows = [t for t in ts if '后台运行' in t or '已完成' in t or '运行中' in t]
            log('团队页后台区 = %r' % ([t[:120] for t in async_rows[:6]],))
            shot('81_team_async')
            # ⑤ 若有运行中的行 → 点停止
            stop_btn = [n for n in s0.find(pi.dump('fin_sheet2'), '停止', clickable=True)
                        if '运行中的行右侧' not in (n.get('content-desc') or '')]
            log('停止按钮可见 = %s' % bool(stop_btn))
            if stop_btn:
                pi.tap(stop_btn[0]['cx'], stop_btn[0]['cy'], wait=2.5)
                log('已点停止')
                time.sleep(5)
                ts2 = texts('fin_after_stop')
                log('停止后统计 = %r' % ([t for t in ts2 if '$' in t or 'tok' in t][:3],))
                shot('82_after_stop')
        else:
            log('团队胶囊未找到')
    finally:
        subprocess.run([pi.ADB, '-s', pi.SERIAL, 'shell', 'rm -rf "%s"' % FX],
                       capture_output=True, timeout=60)
        log('夹具已删')
    log('== 固化后终验结束 ==')


if __name__ == '__main__':
    main()
