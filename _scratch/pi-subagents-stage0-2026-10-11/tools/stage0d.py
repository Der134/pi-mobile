# -*- coding: utf-8 -*-
"""阶段 0-d：禁用 IME → 字面输入扩展路径 → 资产生效复核 → 引擎启动 → /uidemo2 → 清理。"""
import io
import os
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11'
LOG = os.path.join(OUT, 'stage0d.txt')
FIXTURE = r'F:\workspace\pi-mobile\pipocket\fixtures\uidemo2.ts'
REMOTE_DIR = '/sdcard/Download/pipocket-ext'
REMOTE = REMOTE_DIR + '/uidemo2.ts'
IME = 'com.iflytek.inputmethod.miui/.FlyIME'


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def editor_value(tag):
    fields = [n for n in pi.nodes(pi.dump(tag)) if (n.get('class') or '').endswith('EditText')]
    return fields, [n.get('text') for n in fields]


def open_editor(tag):
    s0.goto_rail('设置')
    s0.scroll_top(tag + '_top')
    row, _, _ = s0.scan_down('extensions（本地扩展路径）', tag)
    if not row:
        return None
    pi.tap(row['cx'], row['cy'], wait=2.0)
    return row


def close_editor(tag):
    pi.sh('input', 'keyevent', '111')
    cancel = s0.find(pi.dump(tag), '取消', clickable=True)
    if cancel:
        pi.tap(cancel[0]['cx'], cancel[0]['cy'], wait=1.5)


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    restored = False
    try:
        # 0) 干净重拉 + 禁 IME
        pi.sh('am', 'force-stop', pi.PKG)
        time.sleep(2)
        pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
        time.sleep(6)
        pi.awake_foreground()
        pi.sh('ime', 'disable', IME)
        time.sleep(1)
        log('IME 已禁用；enabled = ' + repr(pi.sh('ime', 'list', '-s').strip().splitlines()[:3]))

        # 1) 资产生效复核
        s0.goto_rail('引擎')
        x = pi.dump('d_engine')
        ts = s0.texts(x)
        banner = [t for t in ts if '引擎资产已过期' in t]
        hero = [t for t in ts if '前台 Service' in t]
        log('资产横幅 = %r' % (banner[:1],))
        log('hero = %r' % ([h[:90] for h in hero[:1]],))
        s0.shot('15_engine_asset_state')

        # 2) 推夹具 + 字面输入
        pi.sh('mkdir', '-p', REMOTE_DIR)
        r = subprocess.run([pi.ADB, '-s', pi.SERIAL, 'push', FIXTURE, REMOTE],
                           capture_output=True, timeout=120)
        log('推送夹具 rc=%d' % r.returncode)
        open_editor('d_reg')
        fields, _ = editor_value('d_reg_open')
        if not fields:
            log('编辑器未找到')
            return
        pi.tap(fields[0]['cx'], fields[0]['cy'], wait=1.2)
        pi.sh('input', 'text', REMOTE)
        time.sleep(0.8)
        _, val = editor_value('d_reg_typed')
        log('输入值 = %r' % (val,))
        if not any(REMOTE == (v or '').strip() for v in val):
            log('输入仍被污染 → 放弃保存')
            close_editor('d_reg_close')
            return
        s = s0.find(pi.dump('d_reg_save'), '保存', clickable=True)
        if s:
            pi.tap(s[0]['cx'], s[0]['cy'], wait=2.0)
        row = open_editor('d_reg_check')
        log('登记后行 = %r' % ((row.get('content-desc') or '').replace('\n', '/') if row else None,))
        close_editor('d_reg_close2')

        # 3) 启动引擎
        s0.goto_rail('引擎')
        x = pi.dump('d_start')
        b = s0.find(x, '启动引擎', clickable=True) or s0.find(x, '强制重启', clickable=True)
        if b:
            pi.tap(b[0]['cx'], b[0]['cy'], wait=2.0)
        running = False
        for i in range(60):
            time.sleep(2)
            x = pi.dump('d_run_%02d' % i)
            ts = s0.texts(x)
            if any('运行中' in t and '前台 Service' in t for t in ts):
                running = True
                break
            if any('引擎异常' in t for t in ts):
                log('引擎异常 = %r' % ([t[:140] for t in ts if '引擎异常' in t][:1],))
                break
        log('引擎运行中 = %s' % running)
        s0.shot('16_engine_running')
        if running:
            card = [t for t in s0.texts(pi.dump('d_card')) if '扩展' in t and '×' in t]
            log('扩展徽标 = %r' % (card[:3],))

            # 4) /uidemo2
            s0.goto_rail('聊天')
            xc = pi.dump('d_chat')
            comp = [n for n in pi.nodes(xc) if (n.get('class') or '').endswith('EditText')]
            if comp:
                pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
                pi.sh('input', 'text', '/uidemo2')
                time.sleep(0.5)
                pi.sh('input', 'keyevent', '66')
                time.sleep(7)
                pi.sh('input', 'keyevent', '111')
                time.sleep(0.6)
                xe = s0.goto_rail('引擎')
                card = [t for t in s0.texts(xe)
                        if ('TITLE-MARKER' in t or 'W1-line' in t or 'K1-状态' in t)]
                log('写入后引擎卡 = %r' % (card[:3],))
                s0.shot('17_card_written')
                s0.goto_rail('聊天')
                cancel = s0.find(pi.dump('d_dlg'), '取消', clickable=True)
                if cancel:
                    pi.tap(cancel[0]['cx'], cancel[0]['cy'], wait=1.5)
                time.sleep(5)
                xe = s0.goto_rail('引擎')
                cl = [t for t in s0.texts(xe)
                      if ('TITLE-MARKER' in t or 'W1-line' in t or 'K1-状态' in t)]
                log('清除后引擎卡 = %r' % (cl[:3],))
                s0.shot('18_card_cleared')

        # 5) 清理
        open_editor('d_clean')
        fields, val = editor_value('d_clean_open')
        if fields:
            pi.tap(fields[0]['cx'], fields[0]['cy'], wait=1.0)
            pi.sh('input', 'keyevent', '123')
            for _ in range(200):
                pi.sh('input', 'keyevent', 'KEYCODE_DEL')
            pi.sh('input', 'keyevent', '111')
            time.sleep(0.8)
            ss = s0.find(pi.dump('d_clean_save'), '保存', clickable=True)
            if ss:
                pi.tap(ss[0]['cx'], ss[0]['cy'], wait=2.0)
        subprocess.run([pi.ADB, '-s', pi.SERIAL, 'shell', 'rm', '-rf', REMOTE_DIR],
                       capture_output=True, timeout=60)
        log('清理完成')
    finally:
        pi.sh('ime', 'enable', IME)
        time.sleep(1)
        pi.sh('ime', 'set', IME)
        restored = True
        log('IME 已恢复 = %s；enabled = %r' % (restored, pi.sh('ime', 'list', '-s').strip().splitlines()[:2]))
    log('== stage0d 结束 ==')


if __name__ == '__main__':
    main()
