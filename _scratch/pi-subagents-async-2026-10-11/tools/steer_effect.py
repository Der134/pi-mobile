# -*- coding: utf-8 -*-
"""steer 送达终验：锁最新活 run → 面板 steer 发 TAG → 看子会话 transcript 是否出现 TAG。"""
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
LOG = os.path.join(OUT, 'steer_effect.txt')
WS = '/storage/emulated/0/pi agent/default'
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
TAG = 'STEER-TEST-9173'
SRC = '/data/user/0/com.pipocket.pipoc/files/pihome/npm/node_modules/pi-subagents/src'
PROMPT = ("Start a background scout run that reads 30 files under " + SRC +
          " in read only mode, one line per file, then replies DONE. Do not wait for it yourself.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_e5.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_e5.png', p)
    pi.sh('rm', '/sdcard/_e5.png')


def texts(tag):
    for _ in range(3):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def live():
    raw = pi.sh('cat', '"%s/_asynclive.json"' % WS)
    try:
        return json.loads(raw)
    except Exception:
        return None


def show(r, label):
    if not r:
        log('%s：目标不在快照前 3' % label)
        return
    log('%s run=%s state=%s events=%s childHits=%s log=%r steer=%r' % (
        label, (r.get('runId') or '')[:8],
        (r.get('terminal') or '').replace('\n', ' ')[:60], r.get('eventCount'),
        r.get('childHits'), {k: v for k, v in (r.get('log') or {}).items() if k in ('Started', 'Ended', 'Duration')},
        r.get('steerRequests')))


def find(target, label):
    snap = live() or {}
    for r in (snap.get('runs') or []):
        if r.get('runId') == target:
            show(r, label)
            return r
    show(None, label)
    return None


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


def top_row(xml):
    import re
    for m in re.finditer(r'<node[^>]*?>', xml):
        t = m.group(0)
        mm = re.search(r'content-desc="([^"]*)"', t)
        d = (mm.group(1) if mm else '')
        if '后台运行' in d or '点一行' in d or '角色视图' in d:
            continue
        sid = re.match(r'^\s*([0-9a-f]{8})', d)
        if sid:
            return sid.group(1), d.replace('\n', ' | ')[:80]
    return None, ''


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    try:
        with open(os.path.join(OUT, '_asyncneedle.txt'), 'w', encoding='utf-8') as f:
            f.write(TAG + '\n')
        os.system('"%s" -s %s push "%s" "%s/_asyncneedle.txt" >nul 2>&1'
                  % (pi.ADB, pi.SERIAL, os.path.join(OUT, '_asyncneedle.txt'), WS))
        before = {r.get('runId') for r in ((live() or {}).get('runs') or [])}
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(7)
        pi.awake_foreground()
        s0.goto_rail('引擎')
        st = s0.find(pi.dump('k0'), '停止引擎', clickable=True)
        if st:
            pi.tap(st[0]['cx'], st[0]['cy'], wait=2.0)
            time.sleep(4)
        b = s0.find(pi.dump('k1'), '启动引擎', clickable=True) or s0.find(pi.dump('k1b'), '强制重启', clickable=True)
        if b:
            pi.tap(b[0]['cx'], b[0]['cy'], wait=2.0)
        for _ in range(40):
            time.sleep(2)
            if any('运行中' in t and '前台 Service' in t for t in texts('k_run')):
                break
        log('引擎已起（needle=%s）' % TAG)
        if not type_send(PROMPT, 'K_send'):
            log('输入失败'); return
        target = None
        for i in range(20):
            time.sleep(4)
            snap = live() or {}
            new = [r for r in (snap.get('runs') or []) if r.get('runId') not in before]
            if new:
                target = new[0]['runId']
                log('目标 = %s' % target[:8])
                break
        if not target:
            log('未发现新 run'); return
        # 面板 → steer
        ok = False
        for i in range(12):
            if not open_sheet('K_%02d' % i):
                continue
            short, desc = top_row(pi.dump('K_sheet_%02d' % i))
            log('面板尝试%02d 顶部=%r %r' % (i, short, desc))
            if short and target.startswith(short):
                ok = True
                break
            pi.sh('input', 'keyevent', '111')
            time.sleep(1)
        if not ok:
            log('顶部行与目标不一致'); return
        btns = s0.find(pi.dump('K_btns'), 'steer', clickable=True)
        log('steer 按钮=%s' % bool(btns))
        if not btns:
            return
        pi.tap(btns[0]['cx'], btns[0]['cy'], wait=1.5)
        try:
            pi.sh('ime', 'disable', IME)
            time.sleep(1.0)
            field = [n for n in pi.nodes(pi.dump('K_dlg')) if (n.get('class') or '').endswith('EditText')]
            if field:
                pi.tap(field[0]['cx'], field[0]['cy'], wait=0.8)
                pi.sh('input', 'text', TAG)
                time.sleep(0.5)
            send = s0.find(pi.dump('K_dlg2'), '发送', clickable=True)
            if send:
                pi.tap(send[0]['cx'], send[0]['cy'], wait=2.0)
                log('steer 已发送 %s @%s' % (TAG, time.strftime('%H:%M:%S')))
        finally:
            pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
        for k in range(6):
            time.sleep(10)
            find(target, 'steer +%ds' % ((k + 1) * 10))
        shot('103_steer_delivered')
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== steer 送达终验结束 ==')


if __name__ == '__main__':
    main()
