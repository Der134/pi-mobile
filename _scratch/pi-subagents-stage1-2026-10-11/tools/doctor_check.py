# -*- coding: utf-8 -*-
"""阶段 1-b：重启引擎加载 pi-subagents → 零成本 `/subagents-doctor` 取证。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage1-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
os.makedirs(SHOTS, exist_ok=True)
LOG = os.path.join(OUT, 'doctor.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_s1b.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_s1b.png', p)
    pi.sh('rm', '/sdcard/_s1b.png')
    return p


def texts(tag):
    return s0.texts(pi.dump(tag))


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
        time.sleep(1)

        # 启动引擎
        s0.goto_rail('引擎')
        x = pi.dump('d_engine')
        b = s0.find(x, '启动引擎', clickable=True) or s0.find(x, '强制重启', clickable=True)
        if b:
            pi.tap(b[0]['cx'], b[0]['cy'], wait=2.0)
        running = False
        for i in range(60):
            time.sleep(2)
            ts = texts('d_run_%02d' % i)
            if any('运行中' in t and '前台 Service' in t for t in ts):
                running = True
                break
            if any('引擎异常' in t for t in ts):
                log('引擎异常 = %r' % ([t[:160] for t in ts if '引擎异常' in t][:1],))
                break
        log('引擎运行中 = %s' % running)
        card = [t for t in texts('d_card') if '扩展' in t and '×' in t]
        log('引擎卡徽标 = %r' % ([c[:220] for c in card[:2]],))
        shot('04_engine_with_pkg')
        if not running:
            return

        # /subagents-doctor（零成本）
        s0.goto_rail('聊天')
        comp = [n for n in pi.nodes(pi.dump('d_chat'))
                if (n.get('class') or '').endswith('EditText')]
        if not comp:
            log('composer 未找到'); return
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
        pi.sh('input', 'text', '/subagents-doctor')
        time.sleep(0.8)
        typed = [n.get('text') for n in pi.nodes(pi.dump('d_typed'))
                 if (n.get('class') or '').endswith('EditText')]
        log('composer 值 = %r' % (typed,))
        if not any((v or '').strip() == '/subagents-doctor' for v in typed):
            log('输入非字面，终止'); return
        pi.sh('input', 'keyevent', '66')
        time.sleep(20)
        pi.sh('input', 'keyevent', '111')
        time.sleep(1)
        ts = texts('d_doctor')
        hits = [t for t in ts if ('Subagents doctor' in t or 'doctor report' in t
                                  or 'async support' in t or 'agents: total' in t
                                  or 'fan-out budget' in t)]
        log('doctor 命中行数 = %d' % len(hits))
        for h in hits[:6]:
            log('  ' + h[:600].replace('\n', ' / '))
        shot('05_doctor_result')
        # 统计条（零计费核对）
        stat = [t for t in ts if ('$' in t or '上下文' in t or t.strip().endswith('条'))]
        log('统计条 = %r' % ([s[:60] for s in stat[:6]],))
    finally:
        if ok_ime:
            pi.sh('ime', 'enable', IME)
            time.sleep(1)
            pi.sh('ime', 'set', IME)
            log('IME 恢复 = %s' % (IME in pi.sh('ime', 'list', '-s')))
    log('== stage1-b 结束 ==')


if __name__ == '__main__':
    main()
