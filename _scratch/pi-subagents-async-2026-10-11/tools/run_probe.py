# -*- coding: utf-8 -*-
"""推送探针扩展 → 重启引擎 → 触发 /asyncprobe（零模型调用）→ 读回报告。"""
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
LOG = os.path.join(OUT, 'probe_run.txt')
SRC = os.path.join(OUT, 'probe', 'asyncprobe.ts')
WS = '/storage/emulated/0/pi agent/default'
IME = 'com.iflytek.inputmethod.miui/.FlyIME'


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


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
    pi.sh('mkdir', '-p', '%s/.pi/extensions' % WS)
    subprocess.run([pi.ADB, '-s', pi.SERIAL, 'push', SRC, '%s/.pi/extensions/asyncprobe.ts' % WS],
                   capture_output=True, timeout=60)
    log('扩展已推：' + pi.sh('ls', '%s/.pi/extensions' % WS).strip())

    ok_ime = False
    try:
        # 重拉 + 重启引擎（加载项目扩展）
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(6)
        pi.awake_foreground()
        s0.goto_rail('引擎')
        x = pi.dump('ap0')
        stop = s0.find(x, '停止引擎', clickable=True)
        if stop:
            pi.tap(stop[0]['cx'], stop[0]['cy'], wait=2.0)
            for _ in range(20):
                time.sleep(1.5)
                if any('引擎已停止' in t for t in texts('ap_stop')):
                    break
        x = pi.dump('ap1')
        b = s0.find(x, '启动引擎', clickable=True) or s0.find(x, '强制重启', clickable=True)
        if b:
            pi.tap(b[0]['cx'], b[0]['cy'], wait=2.0)
        running = False
        for _ in range(60):
            time.sleep(2)
            ts = texts('ap_run')
            if any('运行中' in t and '前台 Service' in t for t in ts):
                running = True
                break
        card = [t for t in texts('ap_card') if '扩展' in t and '×' in t]
        log('引擎运行中 = %s；扩展卡 = %r' % (running, [c[:130] for c in card[:1]]))
        if not running:
            return

        # 触发扩展命令（零模型调用：App 侧显示「已由扩展处理」）
        pi.sh('ime', 'disable', IME)
        ok_ime = True
        time.sleep(1.5)
        s0.goto_rail('聊天')
        comp = [n for n in pi.nodes(pi.dump('ap_chat'))
                if (n.get('class') or '').endswith('EditText')]
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
        pi.sh('input', 'keyevent', '123')
        for _ in range(40):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'text', '/asyncprobe')
        time.sleep(0.6)
        val = [n.get('text') for n in pi.nodes(pi.dump('ap_typed'))
               if (n.get('class') or '').endswith('EditText')]
        log('composer = %r' % (val[:1],))
        pi.sh('input', 'keyevent', '66')
        time.sleep(3)
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME); ok_ime = False

        # 等报告文件出现
        got = False
        for i in range(20):
            time.sleep(3)
            ls = pi.sh('ls', '-la', '%s/_async_probe.md' % WS)
            if '_async_probe.md' in ls:
                got = True
                log('报告已生成（第 %d 次轮询）' % i)
                break
            ts = texts('ap_wait_%02d' % i)
            log('轮询%02d 屏幕=%r' % (i, [t[:60] for t in ts if '扩展' in t or 'SnackBar' in t][:2]))
        log('报告存在 = %s' % got)
        log('屏幕提示 = %r' % ([t[:80] for t in texts('ap_final') if '扩展' in t][:3],))
    finally:
        if ok_ime:
            pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
            log('IME 兜底恢复')
    log('== 探针执行结束 ==')


if __name__ == '__main__':
    main()
