# -*- coding: utf-8 -*-
"""后台/异步子代理真机验证（零构建版）：推 bootstrap 扩展 + 夹具 → 重启引擎 → 让模型起**后台** scout 并回收结果。

唯一计费步骤（约 $0.02~0.04）：async 默认开启，提示词不提 async。"""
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
LOG = os.path.join(OUT, 'async_run.txt')
WS = '/storage/emulated/0/pi agent/default'
FX = WS + '/fx6'
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
BOOT = os.path.join(OUT, 'probe', 'asyncbootstrap.js')
PROMPT = ("Start a background scout run on ./fx6 in read only mode. Read the 2 files and report each "
          "MARKER string. Wait for the background run to finish, then give me the markers. Under 70 words.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_async.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_async.png', p)
    pi.sh('rm', '/sdcard/_async.png')
    return p


def texts(tag):
    for _ in range(4):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(2)
    return []


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    # 夹具
    pi.sh('mkdir', '-p', '"%s"' % FX)
    tmp = os.path.join(os.environ.get('TEMP', '.'), 'fx6')
    os.makedirs(tmp, exist_ok=True)
    for n, body in (('bg1.txt', 'FX6-MARKER-BG-ONE-4141\n'), ('bg2.txt', 'FX6-MARKER-BG-TWO-5252\n')):
        with open(os.path.join(tmp, n), 'w', encoding='utf-8') as f:
            f.write(body)
        subprocess.run([pi.ADB, '-s', pi.SERIAL, 'push', os.path.join(tmp, n), '%s/%s' % (FX, n)],
                       capture_output=True, timeout=60)
    # bootstrap 扩展
    pi.sh('mkdir', '-p', '"%s/.pi/extensions"' % WS)
    subprocess.run([pi.ADB, '-s', pi.SERIAL, 'push', BOOT, '%s/.pi/extensions/asyncbootstrap.js' % WS],
                   capture_output=True, timeout=60)
    log('扩展与夹具已推：' + pi.sh('ls', '"%s/.pi/extensions"' % WS).strip().replace('\n', ', '))

    ok_ime = False
    try:
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(6)
        pi.awake_foreground()
        s0.goto_rail('引擎')
        x = pi.dump('ab0')
        stop = s0.find(x, '停止引擎', clickable=True)
        if stop:
            pi.tap(stop[0]['cx'], stop[0]['cy'], wait=2.0)
            for _ in range(20):
                time.sleep(1.5)
                if any('引擎已停止' in t for t in texts('ab_stop')):
                    break
        x = pi.dump('ab1')
        b = s0.find(x, '启动引擎', clickable=True) or s0.find(x, '强制重启', clickable=True)
        if b:
            pi.tap(b[0]['cx'], b[0]['cy'], wait=2.0)
        running = False
        for _ in range(60):
            time.sleep(2)
            ts = texts('ab_run')
            if any('运行中' in t and '前台 Service' in t for t in ts):
                running = True
                break
        card = [t for t in texts('ab_card') if '扩展' in t and '×' in t]
        log('引擎运行中 = %s；扩展卡 = %r' % (running, [c[:110] for c in card[:1]]))
        if not running:
            return
        # 取证：bootstrap 是否注入 PATH
        boot = pi.sh('cat', '"%s/_async_bootstrap.txt"' % WS)
        log('bootstrap 文件 = %r' % (boot.strip()[:300],))

        # 输入 prompt
        pi.sh('ime', 'disable', IME)
        ok_ime = True
        time.sleep(1.5)
        s0.goto_rail('聊天')
        comp = [n for n in pi.nodes(pi.dump('ab_chat'))
                if (n.get('class') or '').endswith('EditText')]
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
        pi.sh('input', 'keyevent', '123')
        for _ in range(60):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
        time.sleep(0.6)
        val = [n.get('text') for n in pi.nodes(pi.dump('ab_typed'))
               if (n.get('class') or '').endswith('EditText')]
        log('字面 = %s' % any((v or '').strip() == PROMPT for v in val))
        if not any((v or '').strip() == PROMPT for v in val):
            return
        pi.sh('input', 'keyevent', '66')
        time.sleep(2)
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME); ok_ime = False

        # 轮询：找 detached/后台线索 + 标记
        for i in range(45):
            time.sleep(10)
            ts = texts('ab_wait_%02d' % i)
            marks = [t for t in ts if 'FX6-MARKER' in t]
            tools = [t for t in ts if any(k in t.lower() for k in ('subagent', 'bg_wait'))]
            det = [t for t in ts if 'detached' in t.lower() or '后台' in t or 'background' in t.lower()]
            stats = [t for t in ts if '步' in t and 'tok' in t]
            log('轮询%02d tools=%r det=%d marks=%d %r' % (
                i, [t[:70] for t in tools[:2]], len(det), len(marks), stats[:1]))
            if marks:
                break
        ts = texts('ab_final')
        log('工具卡 = %r' % ([t[:130] for t in ts if any(k in t.lower() for k in ('subagent', 'bg_wait'))][:4],))
        log('detached 线索 = %r' % ([t[:150] for t in ts if 'detached' in t.lower()][:2],))
        log('标记 = %r' % ([m[:90] for m in ts if 'FX6-MARKER' in m][:3],))
        log('统计 = %r' % ([t for t in ts if '$' in t or 'tok' in t][:3],))
        shot('70_async_result')
    finally:
        if ok_ime:
            pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
            log('IME 兜底恢复')
        subprocess.run([pi.ADB, '-s', pi.SERIAL, 'shell', 'rm -rf "%s"' % FX],
                       capture_output=True, timeout=60)
        log('夹具已删')
    log('== 异步验证结束 ==')


if __name__ == '__main__':
    main()
