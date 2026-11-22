# -*- coding: utf-8 -*-
"""停止/steer **效果**取证 v2（文件驱动，不敲命令）：扩展每 5s 落 _asynclive.json，脚本只读文件。"""
import io
import json
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-async-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
LOG = os.path.join(OUT, 'effect2.txt')
WS = '/storage/emulated/0/pi agent/default'
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
SRC = '/data/user/0/com.pipocket.pipoc/files/pihome/npm/node_modules/pi-subagents/src'
TAG = 'STEER-TEST-9173'
LONG = ("Start a background scout run that reads 40 files under " + SRC +
        " in read only mode, one line per file. Wait for it, then give me a 15-word summary.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_e2.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_e2.png', p)
    pi.sh('rm', '/sdcard/_e2.png')


def texts(tag):
    for _ in range(3):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def live():
    """读扩展落盘的快照。"""
    raw = pi.sh('cat', '"%s/_asynclive.json"' % WS)
    try:
        return json.loads(raw)
    except Exception:
        return None


def summarize(snap, label):
    if not snap:
        log('%s：快照不可读' % label)
        return None
    runs = snap.get('runs') or []
    log('%s：needle=%r runs=%d' % (label, snap.get('needle'), len(runs)))
    for r in runs[:2]:
        term = (r.get('terminal') or '').replace('\n', ' ')[:110]
        log('   %s terminal=%s events=%s log=%r hits=%d control=%r' % (
            r.get('runId', '')[:8], term, r.get('eventCount'),
            {k: v for k, v in (r.get('log') or {}).items() if k in ('Started', 'Ended', 'Duration')},
            len(r.get('hits') or []), r.get('control')))
        for h in (r.get('hits') or [])[:1]:
            log('      hit: %s' % h[:180])
    return runs[0] if runs else None


def ensure_chat(tag):
    for attempt in range(3):
        try:
            s0.goto_rail('聊天')
            comp = [n for n in pi.nodes(pi.dump('%s_c%d' % (tag, attempt)))
                    if (n.get('class') or '').endswith('EditText')]
            if comp:
                return comp
        except BaseException:
            pass
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(6)
        pi.awake_foreground()
    return []


def type_send(text, tag):
    try:
        pi.sh('ime', 'disable', IME)
        time.sleep(1.2)
        comp = ensure_chat(tag)
        if not comp:
            log('composer 不可达：%s' % tag)
            return False
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.0)
        pi.sh('input', 'keyevent', '123')
        for _ in range(90):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'text', text.replace(' ', '%s'))
        time.sleep(0.6)
        val = [n.get('text') for n in pi.nodes(pi.dump(tag + '_t'))
               if (n.get('class') or '').endswith('EditText')]
        if not any((v or '').strip() == text for v in val):
            log('字面不符：%r' % (val[:1],))
            return False
        pi.sh('input', 'keyevent', '66')
        time.sleep(2)
        return True
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)


def open_sheet(tag):
    try:
        x = pi.dump(tag + '_pill')
    except Exception:
        return False
    for n in pi.nodes(x):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if '智能体团队' in d and n.get('clickable') == 'true':
            pi.tap(n['cx'], n['cy'], wait=1.3)
            return True
    return False


def running_run(xml):
    import re
    for m in re.finditer(r'<node[^>]*?>', xml):
        t = m.group(0)
        mm = re.search(r'content-desc="([^"]*)"', t)
        d = mm.group(1) if mm else ''
        if '运行中' in d and '后台运行' not in d and len(d.split('·')[0].strip()) == 8:
            return d.split('·')[0].strip()
    return None


def close_sheet():
    pi.sh('input', 'keyevent', '111')
    time.sleep(1.2)


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    try:
        # needle 文件（可写：先清空）
        with open(os.path.join(OUT, '_asyncneedle.txt'), 'w', encoding='utf-8') as f:
            f.write('\n')
        subprocess_push = os.path.join(OUT, '_asyncneedle.txt')
        os.system('"%s" -s %s push "%s" "%s/_asyncneedle.txt" >nul 2>&1' % (pi.ADB, pi.SERIAL, subprocess_push, WS))

        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(7)
        pi.awake_foreground()
        # 引擎重启（加载带定时器的扩展）
        s0.goto_rail('引擎')
        st = s0.find(pi.dump('f0'), '停止引擎', clickable=True)
        if st:
            pi.tap(st[0]['cx'], st[0]['cy'], wait=2.0)
            time.sleep(4)
        b = s0.find(pi.dump('f1'), '启动引擎', clickable=True) or s0.find(pi.dump('f1b'), '强制重启', clickable=True)
        if b:
            pi.tap(b[0]['cx'], b[0]['cy'], wait=2.0)
        for _ in range(40):
            time.sleep(2)
            if any('运行中' in t and '前台 Service' in t for t in texts('f_run')):
                break
        time.sleep(8)
        log('引擎已起；首次快照 = %s' % summarize(live(), '启动后'))

        # ── A. 停止效果 ────────────────────────────────────────────
        if not type_send(LONG, 'A_send'):
            log('A 输入失败'); return
        short = None
        for i in range(20):
            time.sleep(3)
            if not open_sheet('A_%02d' % i):
                continue
            short = running_run(pi.dump('A_sheet_%02d' % i))
            if short:
                log('A 运行中行 = %s' % short)
                close_sheet()
                break
            close_sheet()
        log('A 停止前快照：')
        before = summarize(live(), 'A-before')
        if short:
            if open_sheet('A_stop'):
                xml = pi.dump('A_stop_sheet')
                st_btn = [n for n in s0.find(xml, '停止', clickable=True)
                          if '运行中的行右侧' not in (n.get('content-desc') or '')]
                log('A 停止按钮=%s' % bool(st_btn))
                if st_btn:
                    pi.tap(st_btn[0]['cx'], st_btn[0]['cy'], wait=2.5)
                    log('A 已点停止')
                    shot('97_A_after_stop_click')
                    time.sleep(15)
                    log('A 停止后快照：')
                    summarize(live(), 'A-after')
            close_sheet()

        # ── B. steer 效果 ─────────────────────────────────────────
        with open(os.path.join(OUT, '_asyncneedle.txt'), 'w', encoding='utf-8') as f:
            f.write(TAG + '\n')
        os.system('"%s" -s %s push "%s" "%s/_asyncneedle.txt" >nul 2>&1' % (pi.ADB, pi.SERIAL, subprocess_push, WS))
        if not type_send(LONG, 'B_send'):
            log('B 输入失败'); return
        short2 = None
        for i in range(20):
            time.sleep(3)
            if not open_sheet('B_%02d' % i):
                continue
            short2 = running_run(pi.dump('B_sheet_%02d' % i))
            if short2:
                log('B 运行中行 = %s' % short2)
                break
            close_sheet()
        if short2:
            btns = s0.find(pi.dump('B_btns'), 'steer', clickable=True)
            log('B steer 按钮=%s' % bool(btns))
            if btns:
                pi.tap(btns[0]['cx'], btns[0]['cy'], wait=1.5)
                try:
                    pi.sh('ime', 'disable', IME)
                    time.sleep(1.0)
                    field = [n for n in pi.nodes(pi.dump('B_dlg')) if (n.get('class') or '').endswith('EditText')]
                    if field:
                        pi.tap(field[0]['cx'], field[0]['cy'], wait=0.8)
                        pi.sh('input', 'text', TAG)
                        time.sleep(0.5)
                    send = s0.find(pi.dump('B_dlg2'), '发送', clickable=True)
                    if send:
                        pi.tap(send[0]['cx'], send[0]['cy'], wait=2.0)
                        log('B steer 已发送：%s' % TAG)
                finally:
                    pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
                time.sleep(20)
                log('B steer 后快照：')
                summarize(live(), 'B-after')
                shot('98_B_after_steer')
        close_sheet()
        ts = texts('fin')
        log('最终统计 = %r' % ([t for t in ts if '$' in t or 'tok' in t][:3],))
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== 效果取证 v2 结束 ==')


if __name__ == '__main__':
    main()
