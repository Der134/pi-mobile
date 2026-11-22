# -*- coding: utf-8 -*-
"""停止 / steer 真机验证（v1.2.42 固化后）：长任务制造「运行中」窗口 → 团队页点 steer / 停止 → 读事件取证。"""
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
LOG = os.path.join(OUT, 'stop_steer.txt')
WS = '/storage/emulated/0/pi agent/default'
FX = WS + '/fx8'
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
DOCS = '/data/user/0/com.pipocket.pipoc/files/pihome/npm/node_modules/pi-subagents/docs'
PROMPT = ("Start a background scout run that reads 12 files under " + DOCS +
          " in read only mode and lists one line per file. Then wait for it and give me a 20-word summary.")
STEER = "Only cover the first 3 files, skip the rest."


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_ss.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_ss.png', p)
    pi.sh('rm', '/sdcard/_ss.png')
    return p


def texts(tag):
    for _ in range(4):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(2)
    return []


def type_into_composer(text, tag):
    pi.sh('ime', 'disable', IME)
    time.sleep(1.2)
    comp = [n for n in pi.nodes(pi.dump(tag + '_c')) if (n.get('class') or '').endswith('EditText')]
    if not comp:
        return False
    pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.0)
    pi.sh('input', 'keyevent', '123')
    for _ in range(80):
        pi.sh('input', 'keyevent', 'KEYCODE_DEL')
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.6)
    val = [n.get('text') for n in pi.nodes(pi.dump(tag + '_t')) if (n.get('class') or '').endswith('EditText')]
    ok = any((v or '').strip() == text for v in val)
    return ok


def open_sheet(tag):
    x = pi.dump(tag + '_pill')
    for n in pi.nodes(x):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if '智能体团队' in d and n.get('clickable') == 'true':
            pi.tap(n['cx'], n['cy'], wait=1.3)
            return True
    return False


def running_row(xml):
    import re
    for m in re.finditer(r'<node[^>]*?>', xml):
        tag = m.group(0)
        if 'clickable="true"' not in tag:
            continue
        mm = re.search(r'content-desc="([^"]*)"', tag)
        d = mm.group(1) if mm else ''
        if '运行中' in d and ('·' in d):
            bb = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', tag)
            if bb:
                x1, y1, x2, y2 = map(int, bb.groups())
                return (x1, y1, x2, y2), d[:80]
    return None, ''


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    ime_off = False
    try:
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(7)
        pi.awake_foreground()
        log('App 已拉起')

        # ① 发长任务（后台）
        if not type_into_composer(PROMPT, 'ss_send'):
            log('输入失败'); return
        ime_off = True
        pi.sh('input', 'keyevent', '66')
        time.sleep(2)
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME); ime_off = False
        log('长任务已发')

        # ② 等出现运行中的后台行（轮询开面板）
        steered = stopped = False
        for i in range(12):
            time.sleep(3)
            if not open_sheet('ss_%02d' % i):
                continue
            xml = pi.dump('ss_sheet_%02d' % i)
            row, desc = running_row(xml)
            log('尝试%02d 运行中行=%s %r' % (i, bool(row), desc))
            if not row:
                pi.sh('input', 'keyevent', '111')
                time.sleep(1)
                continue
            shot('90_sheet_running_async')
            # ③ steer：点该行的 steer 按钮
            btns = [n for n in s0.find(xml, 'steer', clickable=True)]
            if btns and not steered:
                pi.tap(btns[0]['cx'], btns[0]['cy'], wait=1.5)
                if type_into_composer(STEER, 'ss_steer'):
                    ime_off = True
                    send = s0.find(pi.dump('ss_steer_dlg'), '发送', clickable=True)
                    if send:
                        pi.tap(send[0]['cx'], send[0]['cy'], wait=2.0)
                        steered = True
                        log('steer 已发送')
                    pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME); ime_off = False
            # ④ 停止：重开面板点停止
            time.sleep(2)
            if open_sheet('ss_stop'):
                xml2 = pi.dump('ss_stop_sheet')
                r2, d2 = running_row(xml2)
                st = [n for n in s0.find(xml2, '停止', clickable=True) if '运行中的行右侧' not in (n.get('content-desc') or '')]
                log('停止按钮=%s 行=%r' % (bool(st), d2[:50]))
                if st and r2:
                    pi.tap(st[0]['cx'], st[0]['cy'], wait=2.5)
                    stopped = True
                    log('停止已点击')
            break
        log('steered=%s stopped=%s' % (steered, stopped))
        time.sleep(6)
        shot('91_after_stop_steer')

        # ⑤ 事件取证
        if type_into_composer('/asyncevents', 'ss_ev'):
            ime_off = True
            pi.sh('input', 'keyevent', '66')
            time.sleep(6)
            pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME); ime_off = False
            rpt = pi.sh('cat', '"%s/_asyncevents.json"' % WS)
            log('asyncevents = %s' % rpt.strip()[:1400])
    finally:
        if ime_off:
            pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
            log('IME 兜底恢复')
    log('== 停止/steer 验证结束 ==')


if __name__ == '__main__':
    main()
