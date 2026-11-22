# -*- coding: utf-8 -*-
"""停止动作复验（v2）：用较长子任务拉宽运行窗口；面板只开一次，持续轮询行内「停止」。"""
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
LOG = os.path.join(OUT, 'stop2.txt')
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
DOCS = '/data/user/0/com.pipocket.pipoc/files/pihome/npm/node_modules/pi-subagents/docs'
PROMPT = ("Use the scout agent to recon the directory " + DOCS +
          " in read only mode. Read 3 files and give one line each. Under 120 words.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_s4b.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_s4b.png', p)
    pi.sh('rm', '/sdcard/_s4b.png')
    return p


def dump(tag):
    for i in range(3):
        try:
            return s0.texts(pi.dump('%s_%d' % (tag, i))), pi.dump('%s_x%d' % (tag, i))
        except Exception:
            time.sleep(1.5)
    return [], ''


def open_sheet():
    x = pi.dump('s4b_pill')
    for n in pi.nodes(x):
        d = (n.get('content-desc') or '') + (n.get('text') or '')
        if '智能体团队' in d and n.get('clickable') == 'true':
            pi.tap(n['cx'], n['cy'], wait=1.2)
            return True
    return False


def row_running(xml_text):
    """行级判定：某个 clickable 行的 desc 同时含 scout 与 运行中，并给出该行 bounds。"""
    nodes = []
    import re
    for m in re.finditer(r'<node[^>]*?>', xml_text):
        tag = m.group(0)
        if 'clickable="true"' not in tag:
            continue
        d = ''
        mm = re.search(r'content-desc="([^"]*)"', tag)
        if mm:
            d = mm.group(1)
        if 'scout' in d and '运行中' in d:
            bb = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', tag)
            if bb:
                x1, y1, x2, y2 = map(int, bb.groups())
                nodes.append(((x1, y1, x2, y2), d[:80]))
    return nodes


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
        time.sleep(1.5)
        s0.goto_rail('聊天')
        comp = [n for n in pi.nodes(pi.dump('s4b_chat'))
                if (n.get('class') or '').endswith('EditText')]
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
        pi.sh('input', 'keyevent', '123')
        for _ in range(60):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
        time.sleep(0.6)
        val = [n.get('text') for n in pi.nodes(pi.dump('s4b_typed'))
               if (n.get('class') or '').endswith('EditText')]
        log('字面 = %s' % any((v or '').strip() == PROMPT for v in val))
        if not any((v or '').strip() == PROMPT for v in val):
            return
        pi.sh('input', 'keyevent', '66')
        time.sleep(2)
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME); ok_ime = False

        if not open_sheet():
            log('胶囊未找到'); return
        found = False
        for i in range(30):
            ts, xml = dump('s4b_sheet_%02d' % i)
            rows = row_running(xml)
            stop_btn = s0.find(xml, '停止', clickable=True)
            stop_btn = [b for b in stop_btn if '运行中的行右侧' not in (b.get('content-desc') or '')]
            log('轮询%02d 运行中行=%d 停止按钮=%s' % (i, len(rows), bool(stop_btn)))
            if rows and stop_btn:
                shot('55_sheet_running')
                pi.tap(stop_btn[0]['cx'], stop_btn[0]['cy'], wait=2.5)
                found = True
                break
            if not rows and i > 4 and any('成功' in t for t in ts if 'scout' in t):
                log('运行已结束（未捕捉到运行窗口）')
                break
            time.sleep(1.5)
        log('已点停止 = %s' % found)
        time.sleep(4)
        ts2, _ = dump('s4b_after')
        log('停止后统计 = %r' % ([t for t in ts2 if '$' in t or 'tok' in t][:3],))
        log('停止后工具卡 = %r' % ([t[:110] for t in ts2 if 'subagent' in t.lower() or '中止' in t][:3],))
        log('仍在生成 = %s' % any('停止生成' in t for t in ts2))
        shot('56_after_stop')
    finally:
        if ok_ime:
            pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
            log('IME 兜底恢复')
    log('== 停止复验结束 ==')


if __name__ == '__main__':
    main()
