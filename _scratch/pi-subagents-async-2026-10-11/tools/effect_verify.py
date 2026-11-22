# -*- coding: utf-8 -*-
"""停止/steer **效果**取证（v1.2.44）：长任务 → 记录 runId → 点停止/steer → 按 runId 复核产物变化。"""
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
LOG = os.path.join(OUT, 'effect_verify.txt')
WS = '/storage/emulated/0/pi agent/default'
IME = 'com.iflytek.inputmethod.miui/.FlyIME'
SRC = '/data/user/0/com.pipocket.pipoc/files/pihome/npm/node_modules/pi-subagents/src'
STEER_TAG = 'STEER-TEST-9173'
LONG = ("Start a background scout run that reads 40 files under " + SRC +
        " in read only mode, one line per file. Wait for it, then give me a 15-word summary.")
STEER_LONG = ("Start a background scout run that reads 40 files under " + SRC +
              " in read only mode and reports one line per file. Wait for it and summarize in 15 words.")


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def shot(name):
    pi.sh('screencap', '-p', '/sdcard/_eff.png')
    p = os.path.join(SHOTS, name + '.png')
    pi.pull('/sdcard/_eff.png', p)
    pi.sh('rm', '/sdcard/_eff.png')
    return p


def texts(tag):
    for _ in range(3):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def ensure_chat(tag):
    """确保聊天页 + composer 在位（失败则重拉 App），返回 composer 节点。"""
    for attempt in range(3):
        try:
            s0.goto_rail('聊天')
            comp = [n for n in pi.nodes(pi.dump('%s_chk%d' % (tag, attempt)))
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
    """输入并发送（含 IME 配方与字面复读）；返回是否成功。"""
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
        val = [n.get('text') for n in pi.nodes(pi.dump(tag + '_t')) if (n.get('class') or '').endswith('EditText')]
        if not any((v or '').strip() == text for v in val):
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
    """返回 (shortId, bounds) —— 面板里第一行「运行中」的后台运行。"""
    import re
    for m in re.finditer(r'<node[^>]*?>', xml):
        tag = m.group(0)
        mm = re.search(r'content-desc="([^"]*)"', tag)
        d = mm.group(1) if mm else ''
        if '运行中' in d and '·' in d and '后台运行' not in d:
            sid = d.split('·')[0].strip()
            bb = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', tag)
            return sid, tuple(map(int, bb.groups())) if bb else None
    return None, None


def close_sheet():
    """关掉团队面板（ESC）—— 面板会遮住左侧 rail，不关就导航不到聊天页。"""
    pi.sh('input', 'keyevent', '111')
    time.sleep(1.2)


def inspect(prefix, needle=''):
    close_sheet()
    cmd = ('/asyncinspect %s %s' % (prefix, needle)).strip()
    if not type_send(cmd, 'ev_%s' % prefix[:6]):
        log('检索命令输入失败')
        return None
    time.sleep(6)
    raw = pi.sh('cat', '"%s/_asyncinspect.json"' % WS)
    try:
        return json.loads(raw)
    except Exception:
        log('解析检索结果失败：%r' % raw[:200])
        return None


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    try:
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(7)
        pi.awake_foreground()
        # 引擎重启（加载新增的 asyncinspect 命令）
        s0.goto_rail('引擎')
        st = s0.find(pi.dump('e0'), '停止引擎', clickable=True)
        if st:
            pi.tap(st[0]['cx'], st[0]['cy'], wait=2.0)
            time.sleep(4)
        b = s0.find(pi.dump('e1'), '启动引擎', clickable=True) or s0.find(pi.dump('e1b'), '强制重启', clickable=True)
        if b:
            pi.tap(b[0]['cx'], b[0]['cy'], wait=2.0)
        for _ in range(40):
            time.sleep(2)
            if any('运行中' in t and '前台 Service' in t for t in texts('e_run')):
                break
        card = [t for t in texts('e_card') if '扩展命令' in t]
        log('引擎已起；扩展卡 = %r' % ([c[:80] for c in card[:1]],))

        # ── A. 停止效果 ────────────────────────────────────────────
        if not type_send(LONG, 'stop_send'):
            log('长任务（停止用）输入失败'); return
        short = None
        for i in range(20):
            time.sleep(3)
            if not open_sheet('st_%02d' % i):
                continue
            xml = pi.dump('st_sheet_%02d' % i)
            short, _ = running_run(xml)
            log('找运行中行 尝试%02d → %r' % (i, short))
            if short:
                close_sheet()
                break
            pi.sh('input', 'keyevent', '111')
            time.sleep(1)
        if not short:
            log('未捕捉到运行中行（停止测试跳过）')
        else:
            before = inspect(short)
            b0 = (before or {}).get('found', [{}])[0]
            log('停止前：terminal=%r log=%r events=%s' % (
                (b0.get('terminal') or '')[:120].replace('\n', ' '), b0.get('log'), b0.get('eventCount')))
            if not open_sheet('st_stop'):
                log('重开面板失败'); return
            xml2 = pi.dump('st_stop_sheet')
            sid2, _ = running_run(xml2)
            stbtn = [n for n in s0.find(xml2, '停止', clickable=True)
                     if '运行中的行右侧' not in (n.get('content-desc') or '')]
            log('停止按钮=%s（行=%r）' % (bool(stbtn), sid2))
            if stbtn:
                pi.tap(stbtn[0]['cx'], stbtn[0]['cy'], wait=2.5)
                log('已点停止（%s）' % sid2)
                time.sleep(18)
                after = inspect(sid2 or short)
                a0 = (after or {}).get('found', [{}])[0]
                log('停止后：terminal=%r log=%r events=%s' % (
                    (a0.get('terminal') or '')[:200].replace('\n', ' '), a0.get('log'), a0.get('eventCount')))
                log('停止后最后事件 = %r' % ([e[:120] for e in (a0.get('lastEvents') or [])[-2:]],))
                shot('95_after_stop_effect')

        # ── B. steer 效果 ──────────────────────────────────────────
        if not type_send(STEER_LONG, 'steer_send'):
            log('长任务（steer 用）输入失败'); return
        short2 = None
        for i in range(20):
            time.sleep(3)
            if not open_sheet('sr_%02d' % i):
                continue
            xml = pi.dump('sr_sheet_%02d' % i)
            short2, _ = running_run(xml)
            if short2:
                break
            pi.sh('input', 'keyevent', '111')
            time.sleep(1)
        log('steer 目标 = %r' % short2)
        if short2:
            btns = s0.find(pi.dump('sr_btns'), 'steer', clickable=True)
            if btns:
                pi.tap(btns[0]['cx'], btns[0]['cy'], wait=1.5)
                # 弹窗里的输入框 → 输入 steer 文本 → 发送
                try:
                    pi.sh('ime', 'disable', IME)
                    time.sleep(1.0)
                    field = [n for n in pi.nodes(pi.dump('sr_dlg')) if (n.get('class') or '').endswith('EditText')]
                    if field:
                        pi.tap(field[0]['cx'], field[0]['cy'], wait=0.8)
                        pi.sh('input', 'text', STEER_TAG)
                        time.sleep(0.5)
                    send = s0.find(pi.dump('sr_dlg2'), '发送', clickable=True)
                    if send:
                        pi.tap(send[0]['cx'], send[0]['cy'], wait=2.0)
                        log('steer 已发送：%s' % STEER_TAG)
                finally:
                    pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
                time.sleep(20)
                res = inspect(short2, STEER_TAG)
                f0 = (res or {}).get('found', [{}])[0]
                log('steer 后：hits=%d log=%r events=%s' % (len(f0.get('hits') or []), f0.get('log'), f0.get('eventCount')))
                for h in (f0.get('hits') or [])[:2]:
                    log('  hit: %s' % h[:200])
                shot('96_after_steer_effect')
        ts = texts('eff_final')
        log('最终统计 = %r' % ([t for t in ts if '$' in t or 'tok' in t][:3],))
    finally:
        pi.sh('ime', 'enable', IME); pi.sh('ime', 'set', IME)
    log('== 效果取证结束 ==')


if __name__ == '__main__':
    main()
