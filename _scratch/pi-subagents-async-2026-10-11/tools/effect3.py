# -*- coding: utf-8 -*-
"""停止/steer **效果**取证 v3：子代理任务 = `sleep 120`（窗口 2 分钟）⇒ 中途 steer + 停止，用控制通道与终态取证。"""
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
LOG = os.path.join(OUT, 'effect3.txt')
WS = '/storage/emulated/0/pi agent/default'
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
TAG = 'STEER-TEST-9173'
# 让子代理保持 2 分钟：任务就是跑 sleep 120（模型只需一次 bash 调用）。
# ⚠️ 提示词不含反引号/单引号/括号 —— adb shell 会把反引号当命令替换、把引号截断（真机踩过）。
PROMPT = ("Start a background scout run whose task is exactly this: run the bash command "
          "sleep 120 and then reply DONE. Do not do anything else. Do not wait for it yourself.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_e3.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_e3.png', p)
    pi.sh('rm', '/sdcard/_e3.png')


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


def top(snap, label):
    if not snap or not snap.get('runs'):
        log('%s：无快照/无 run' % label)
        return None
    r = snap['runs'][0]
    log('%s：run=%s events=%s stop=%r steer=%r log=%r terminal_state=%s' % (
        label, r.get('runId', '')[:8], r.get('eventCount'), r.get('stopRequests'),
        r.get('steerRequests'),
        {k: v for k, v in (r.get('log') or {}).items() if k in ('Started', 'Ended', 'Duration')},
        (re_search_state(r.get('terminal') or ''))))
    for h in (r.get('hits') or [])[:1]:
        log('   hit: %s' % h[:200])
    return r


def re_search_state(t):
    import re
    m = re.search(r'"state":\s*"([^"]+)"', t)
    return m.group(1) if m else '?'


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
    """运行中的后台行 → 8 位短 id（desc 可能是 'xxxx · single\\n运行中' 或 'xxxx\\n运行中'）。"""
    import re
    for m in re.finditer(r'<node[^>]*?>', xml):
        t = m.group(0)
        mm = re.search(r'content-desc="([^"]*)"', t)
        d = mm.group(1) if mm else ''
        if '运行中' not in d or '后台运行' in d:
            continue
        sid = re.match(r'^\s*([0-9a-f]{8})', d)
        if sid:
            return sid.group(1)
    return None


def sheet_rows(xml):
    import re
    out = []
    for m in re.finditer(r'<node[^>]*?>', xml):
        t = m.group(0)
        mm = re.search(r'content-desc="([^"]*)"', t)
        d = (mm.group(1) if mm else '').replace('\n', ' | ')
        if '后台运行' in d or '运行中' in d or '已完成' in d:
            out.append(d[:90])
    return out


def close_sheet():
    pi.sh('input', 'keyevent', '111')
    time.sleep(1.2)


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    try:
        # needle 文件
        with open(os.path.join(OUT, '_asyncneedle.txt'), 'w', encoding='utf-8') as f:
            f.write(TAG + '\n')
        os.system('"%s" -s %s push "%s" "%s/_asyncneedle.txt" >nul 2>&1'
                  % (pi.ADB, pi.SERIAL, os.path.join(OUT, '_asyncneedle.txt'), WS))

        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(7)
        pi.awake_foreground()
        s0.goto_rail('引擎')
        st = s0.find(pi.dump('g0'), '停止引擎', clickable=True)
        if st:
            pi.tap(st[0]['cx'], st[0]['cy'], wait=2.0)
            time.sleep(4)
        b = s0.find(pi.dump('g1'), '启动引擎', clickable=True) or s0.find(pi.dump('g1b'), '强制重启', clickable=True)
        if b:
            pi.tap(b[0]['cx'], b[0]['cy'], wait=2.0)
        for _ in range(40):
            time.sleep(2)
            if any('运行中' in t and '前台 Service' in t for t in texts('g_run')):
                break
        time.sleep(8)
        log('引擎已起')
        top(live(), '启动后')

        # 发 sleep 任务
        if not type_send(PROMPT, 'S_send'):
            log('输入失败'); return
        short = None
        for i in range(20):
            time.sleep(3)
            if not open_sheet('S_%02d' % i):
                log('S 尝试%02d 面板未打开' % i)
                continue
            xml = pi.dump('S_sheet_%02d' % i)
            short = running_run(xml)
            log('S 尝试%02d 运行中行=%r 面板行=%r' % (i, short, sheet_rows(xml)[:4]))
            if short:
                break
            close_sheet()
        if not short:
            log('未捕捉到运行中行'); return
        close_sheet()
        time.sleep(3)
        log('── 停止前 ──')
        top(live(), 'stop-before')

        # steer
        if open_sheet('S2'):
            btns = s0.find(pi.dump('S2_btns'), 'steer', clickable=True)
            log('steer 按钮=%s' % bool(btns))
            if btns:
                pi.tap(btns[0]['cx'], btns[0]['cy'], wait=1.5)
                try:
                    pi.sh('ime', 'disable', IME)
                    time.sleep(1.0)
                    field = [n for n in pi.nodes(pi.dump('S2_dlg')) if (n.get('class') or '').endswith('EditText')]
                    if field:
                        pi.tap(field[0]['cx'], field[0]['cy'], wait=0.8)
                        pi.sh('input', 'text', TAG)
                        time.sleep(0.5)
                    send = s0.find(pi.dump('S2_dlg2'), '发送', clickable=True)
                    if send:
                        pi.tap(send[0]['cx'], send[0]['cy'], wait=2.0)
                        log('steer 已发送 %s' % TAG)
                finally:
                    pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
            time.sleep(8)
            log('── steer 后 ──')
            top(live(), 'steer-after')
            shot('99_steer_sent')

        # 停止
        if open_sheet('S3'):
            xml = pi.dump('S3_sheet')
            st_btn = [n for n in s0.find(xml, '停止', clickable=True)
                      if '运行中的行右侧' not in (n.get('content-desc') or '')]
            log('停止按钮=%s' % bool(st_btn))
            if st_btn:
                pi.tap(st_btn[0]['cx'], st_btn[0]['cy'], wait=2.5)
                log('已点停止 @%s' % time.strftime('%H:%M:%S'))
                for k in range(4):
                    time.sleep(8)
                    log('── 停止后 +%ds ──' % ((k + 1) * 8))
                    top(live(), 'stop-after+%d' % ((k + 1) * 8))
                shot('100_after_stop')
        close_sheet()
        ts = texts('fin3')
        log('最终统计 = %r' % ([t for t in ts if '$' in t or 'tok' in t][:3],))
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== 效果取证 v3 结束 ==')


if __name__ == '__main__':
    main()
