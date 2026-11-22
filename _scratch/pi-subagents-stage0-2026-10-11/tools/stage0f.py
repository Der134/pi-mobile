# -*- coding: utf-8 -*-
"""阶段 0-f：/uidemo2 写入态 vs 取消态 完整取证（禁 IME 输入；含引擎重启与清理）。"""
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
LOG = os.path.join(OUT, 'stage0f.txt')
FIXTURE = r'F:\workspace\pi-mobile\pipocket\fixtures\uidemo2.ts'
REMOTE_DIR = '/sdcard/Download/pipocket-ext'
REMOTE = REMOTE_DIR + '/uidemo2.ts'
IME = 'com.iflytek.inputmethod.miui/.FlyIME'


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def texts(tag):
    return s0.texts(pi.dump(tag))


def composer_clear():
    s0.goto_rail('聊天')
    comp = [n for n in pi.nodes(pi.dump('f_cc'))
            if (n.get('class') or '').endswith('EditText')]
    if not comp:
        return False
    pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.0)
    pi.sh('input', 'keyevent', '123')
    for _ in range(80):
        pi.sh('input', 'keyevent', 'KEYCODE_DEL')
    pi.sh('input', 'keyevent', '111')
    time.sleep(0.6)
    c2 = [n for n in pi.nodes(pi.dump('f_cc2')) if (n.get('class') or '').endswith('EditText')]
    log('composer 清空后 = %r' % ([n.get('text') for n in c2],))
    return True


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

        composer_clear()

        # 推夹具 + 登记
        pi.sh('mkdir', '-p', REMOTE_DIR)
        subprocess.run([pi.ADB, '-s', pi.SERIAL, 'push', FIXTURE, REMOTE],
                       capture_output=True, timeout=120)
        s0.goto_rail('设置')
        s0.scroll_top('f_set')
        row, _, _ = s0.scan_down('extensions（本地扩展路径）', 'f_ext')
        if not row:
            log('extensions 行未找到'); return
        pi.tap(row['cx'], row['cy'], wait=2.0)
        fields = [n for n in pi.nodes(pi.dump('f_editor'))
                  if (n.get('class') or '').endswith('EditText')]
        pi.tap(fields[0]['cx'], fields[0]['cy'], wait=1.0)
        pi.sh('input', 'text', REMOTE)
        time.sleep(0.8)
        val = [n.get('text') for n in pi.nodes(pi.dump('f_typed'))
               if (n.get('class') or '').endswith('EditText')]
        log('登记输入 = %r' % (val,))
        if not any(REMOTE == (v or '').strip() for v in val):
            log('输入未通过，终止'); return
        sv = s0.find(pi.dump('f_save'), '保存', clickable=True)
        if sv:
            pi.tap(sv[0]['cx'], sv[0]['cy'], wait=2.0)

        # 重启引擎（让扩展真正加载）
        s0.goto_rail('引擎')
        x = pi.dump('f_engine')
        stop = s0.find(x, '停止引擎', clickable=True)
        if stop:
            pi.tap(stop[0]['cx'], stop[0]['cy'], wait=2.0)
            for _ in range(20):
                time.sleep(1.5)
                if any('引擎已停止' in t for t in texts('f_stop_wait')):
                    break
        x = pi.dump('f_engine2')
        st = s0.find(x, '启动引擎', clickable=True) or s0.find(x, '强制重启', clickable=True)
        if st:
            pi.tap(st[0]['cx'], st[0]['cy'], wait=2.0)
        running = False
        for _ in range(45):
            time.sleep(2)
            ts = texts('f_run_wait')
            if any('运行中' in t and '前台 Service' in t for t in ts):
                running = True
                break
        log('引擎运行中 = %s' % running)
        if not running:
            return
        log('扩展徽标 = %r' % ([t for t in texts('f_card0') if '扩展' in t and '×' in t][:2],))

        # /uidemo2（IME 已禁）
        s0.goto_rail('聊天')
        comp = [n for n in pi.nodes(pi.dump('f_chat'))
                if (n.get('class') or '').endswith('EditText')]
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
        pi.sh('input', 'text', '/uidemo2')
        time.sleep(0.6)
        sent = [n.get('text') for n in pi.nodes(pi.dump('f_sent'))
                if (n.get('class') or '').endswith('EditText')]
        log('发送前 composer = %r' % (sent,))
        pi.sh('input', 'keyevent', '66')
        time.sleep(7)
        chat_ts = texts('f_chat_after')
        log('聊天页命中（TITLE/K1/W1/取消/确定）= %r'
            % ([t[:80] for t in chat_ts
                if any(k in t for k in ('TITLE-MARKER', 'K1-状态', 'W1-line', '取消', '确定'))][:6],))
        s0.shot('21_chat_dialog')

        xe = s0.goto_rail('引擎')
        lines = [t for t in s0.texts(xe)
                 if any(k in t for k in ('标题：', '状态', 'W1-line', 'K1-状态', 'uidemo2'))]
        log('对话框期卡片行 = %r' % ([x[:200] for x in lines[:4]],))
        s0.shot('22_card_while_dialog')

        # 取消
        s0.goto_rail('聊天')
        cancel = s0.find(pi.dump('f_dlg'), '取消', clickable=True)
        log('取消按钮 = %s' % bool(cancel))
        if cancel:
            pi.tap(cancel[0]['cx'], cancel[0]['cy'], wait=1.5)
        time.sleep(5)
        xe = s0.goto_rail('引擎')
        lines2 = [t for t in s0.texts(xe)
                  if any(k in t for k in ('标题：', '状态', 'W1-line', 'K1-状态', 'uidemo2'))]
        log('取消后卡片行 = %r' % ([x[:200] for x in lines2[:4]],))
        s0.shot('23_card_after_cancel')

        # 清理
        s0.goto_rail('设置')
        s0.scroll_top('f_clean')
        row, _, _ = s0.scan_down('extensions（本地扩展路径）', 'f_clean2')
        if row:
            pi.tap(row['cx'], row['cy'], wait=2.0)
            fields = [n for n in pi.nodes(pi.dump('f_clean_editor'))
                      if (n.get('class') or '').endswith('EditText')]
            if fields:
                pi.tap(fields[0]['cx'], fields[0]['cy'], wait=1.0)
                pi.sh('input', 'keyevent', '123')
                for _ in range(200):
                    pi.sh('input', 'keyevent', 'KEYCODE_DEL')
                pi.sh('input', 'keyevent', '111')
                time.sleep(0.8)
                sv = s0.find(pi.dump('f_clean_save'), '保存', clickable=True)
                if sv:
                    pi.tap(sv[0]['cx'], sv[0]['cy'], wait=2.0)
        subprocess.run([pi.ADB, '-s', pi.SERIAL, 'shell', 'rm', '-rf', REMOTE_DIR],
                       capture_output=True, timeout=60)
        composer_clear()
        # 停引擎，设备回归空闲
        s0.goto_rail('引擎')
        stop = s0.find(pi.dump('f_stop'), '停止引擎', clickable=True)
        if stop:
            pi.tap(stop[0]['cx'], stop[0]['cy'], wait=2.0)
        log('清理完成（登记已清、夹具已删、composer 已清、引擎已停）')
    finally:
        if ok_ime:
            pi.sh('ime', 'enable', IME)
            time.sleep(1)
            pi.sh('ime', 'set', IME)
            log('IME 恢复；enabled 含目标 = %s'
                % (IME in pi.sh('ime', 'list', '-s')))
    log('== stage0f 结束 ==')


if __name__ == '__main__':
    main()
