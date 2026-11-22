# -*- coding: utf-8 -*-
"""停止/steer 复验 v2（紧密时序）：等 subagent 工具卡出现（= 后台已派发）→ 立刻开团队页 → 点 steer/停止。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-async-2026-10-11'
SHOTS = os.path.join(OUT, 'shots')
LOG = os.path.join(OUT, 'stop_steer2.txt')
WS = '/storage/emulated/0/pi agent/default'
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
DOCS = '/data/user/0/com.pipocket.pipoc/files/pihome/npm/node_modules/pi-subagents/docs'
PROMPT = ("Start a background scout run that reads 25 files under " + DOCS +
          " in read only mode, one line per file. Wait for it, then give me a 15-word summary.")
STEER = "Only cover the first 3 files."


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_ss2.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_ss2.png', p)
    pi.sh('rm', '/sdcard/_ss2.png')
    return p


def texts(tag):
    for _ in range(3):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def type_into(text, tag):
    try:
        pi.sh('ime', 'disable', IME)
        time.sleep(1.2)
        comp = [n for n in pi.nodes(pi.dump(tag + '_c')) if (n.get('class') or '').endswith('EditText')]
        if not comp:
            return False
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.0)
        pi.sh('input', 'keyevent', '123')
        for _ in range(90):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'text', text.replace(' ', '%s'))
        time.sleep(0.6)
        val = [n.get('text') for n in pi.nodes(pi.dump(tag + '_t')) if (n.get('class') or '').endswith('EditText')]
        return any((v or '').strip() == text for v in val)
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)


def open_sheet(tag):
    x = pi.dump(tag + '_pill')
    for n in pi.nodes(x):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if '智能体团队' in d and n.get('clickable') == 'true':
            pi.tap(n['cx'], n['cy'], wait=1.3)
            return True
    return False


def sheet_info(xml):
    import re
    rows = []
    for m in re.finditer(r'<node[^>]*?>', xml):
        tag = m.group(0)
        mm = re.search(r'content-desc="([^"]*)"', tag)
        d = mm.group(1) if mm else ''
        if '·' in d and ('运行中' in d or '已完成' in d or '异常' in d):
            bb = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', tag)
            if bb:
                rows.append((tuple(map(int, bb.groups())), d[:70], 'clickable="true"' in tag))
    return rows


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    try:
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(7)
        pi.awake_foreground()
        if not type_into(PROMPT, 'v2_send'):
            log('输入失败'); return
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
        pi.sh('input', 'keyevent', '66')
        log('长任务已发（25 文件）')

        # 等 subagent 卡出现
        launched = False
        for i in range(30):
            time.sleep(2)
            ts = texts('v2_wait_%02d' % i)
            if any(t.lower().startswith('subagent') for t in ts):
                launched = True
                log('第%d轮见到 subagent 卡' % i)
                break
        log('launched=%s' % launched)
        if not launched:
            return

        # 立刻开面板
        if not open_sheet('v2_open'):
            log('胶囊未找到'); return
        xml = pi.dump('v2_sheet')
        rows = sheet_info(xml)
        log('面板行 = %r' % (rows[:5],))
        shot('92_sheet_live')

        running = [r for r in rows if '运行中' in r[1]]
        if running:
            # steer
            btns = s0.find(xml, 'steer', clickable=True)
            log('steer 按钮 = %s' % bool(btns))
            if btns:
                pi.tap(btns[0]['cx'], btns[0]['cy'], wait=1.5)
                if type_into(STEER, 'v2_steer'):
                    send = s0.find(pi.dump('v2_steer_dlg'), '发送', clickable=True)
                    if send:
                        pi.tap(send[0]['cx'], send[0]['cy'], wait=2.0)
                        log('steer 已发送')
                else:
                    log('steer 文本输入失败')
            # 停止
            time.sleep(2)
            if open_sheet('v2_re'):
                xml2 = pi.dump('v2_sheet2')
                rows2 = sheet_info(xml2)
                st = [n for n in s0.find(xml2, '停止', clickable=True) if '运行中的行右侧' not in (n.get('content-desc') or '')]
                log('重开面板行 = %r 停止按钮=%s' % (rows2[:4], bool(st)))
                if st:
                    pi.tap(st[0]['cx'], st[0]['cy'], wait=2.5)
                    log('停止已点击')
        else:
            log('面板里没有「运行中」行（窗口已过）')
            pi.sh('input', 'keyevent', '111')
        time.sleep(6)
        shot('93_after')
        # 事件取证
        if type_into('/asyncevents', 'v2_ev'):
            pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
            pi.sh('input', 'keyevent', '66')
            time.sleep(8)
            log('asyncevents = %s' % pi.sh('cat', '"%s/_asyncevents.json"' % WS).strip()[:900])
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== v2 结束 ==')


if __name__ == '__main__':
    main()
