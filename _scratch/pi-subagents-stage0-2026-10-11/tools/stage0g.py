# -*- coding: utf-8 -*-
"""阶段 0-g：收尾取证 + 清理（弹层截图 → 取消 → 卡片/日志 → 清登记/夹具/composer → 停引擎）。"""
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
LOG = os.path.join(OUT, 'stage0g.txt')
REMOTE_DIR = '/sdcard/Download/pipocket-ext'


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def texts(tag):
    return s0.texts(pi.dump(tag))


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    pi.awake_foreground()

    # 1) 弹层现场
    dlgs = [t for t in texts('g_dialog') if ('取消' in t or '确定' in t or '请点' in t)]
    log('弹层文本 = %r' % ([d[:120] for d in dlgs[:3]],))
    s0.shot('24_confirm_dialog')

    # 2) 点「否」（走 cancelled 路径；弹层按钮是 是/否，不是 确定/取消）
    xd = pi.dump('g_dlg2')
    cancel = s0.find(xd, '否', clickable=True) or s0.find(xd, '取消', clickable=True)
    log('否/取消可点 = %s' % bool(cancel))
    if cancel:
        pi.tap(cancel[0]['cx'], cancel[0]['cy'], wait=2.0)
    time.sleep(5)

    # 3) 引擎页卡片 + 日志
    s0.goto_rail('引擎')
    ts = texts('g_card')
    hits = [t for t in ts if any(k in t for k in ('标题：', '状态', 'W1-line', 'K1-状态', 'uidemo2'))]
    log('取消后卡片行 = %r' % ([h[:200] for h in hits[:4]],))
    logs = [t for t in ts if ('uidemo2' in t or '步骤' in t or 'setStatus' in t or 'setWidget' in t)]
    log('引擎日志命中 = %r' % ([l[:300] for l in logs[:6]],))
    s0.shot('25_card_after_cancel')

    # 4) 清理：清登记
    s0.goto_rail('设置')
    s0.scroll_top('g_set')
    row, _, _ = s0.scan_down('extensions（本地扩展路径）', 'g_ext')
    if row:
        pi.tap(row['cx'], row['cy'], wait=2.0)
        fields = [n for n in pi.nodes(pi.dump('g_editor'))
                  if (n.get('class') or '').endswith('EditText')]
        if fields:
            pi.tap(fields[0]['cx'], fields[0]['cy'], wait=1.0)
            pi.sh('input', 'keyevent', '123')
            for _ in range(200):
                pi.sh('input', 'keyevent', 'KEYCODE_DEL')
            pi.sh('input', 'keyevent', '111')
            time.sleep(0.8)
            sv = s0.find(pi.dump('g_save'), '保存', clickable=True)
            if sv:
                pi.tap(sv[0]['cx'], sv[0]['cy'], wait=2.0)
    s0.goto_rail('设置')
    s0.scroll_top('g_set2')
    row2, _, _ = s0.scan_down('extensions（本地扩展路径）', 'g_chk')
    log('清登记后 = %r' % ((row2.get('content-desc') or '').replace('\n', '/') if row2 else None,))

    # 5) 清 composer + 删夹具 + 停引擎
    s0.goto_rail('聊天')
    comp = [n for n in pi.nodes(pi.dump('g_chat'))
            if (n.get('class') or '').endswith('EditText')]
    if comp:
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.0)
        pi.sh('input', 'keyevent', '123')
        for _ in range(80):
            pi.sh('input', 'keyevent', 'KEYCODE_DEL')
        pi.sh('input', 'keyevent', '111')
        time.sleep(0.5)
    subprocess.run([pi.ADB, '-s', pi.SERIAL, 'shell', 'rm', '-rf', REMOTE_DIR],
                   capture_output=True, timeout=60)
    s0.goto_rail('引擎')
    stop = s0.find(pi.dump('g_stop'), '停止引擎', clickable=True)
    if stop:
        pi.tap(stop[0]['cx'], stop[0]['cy'], wait=3.0)
    time.sleep(3)
    ts = texts('g_final')
    log('终态 hero = %r' % ([t[:70] for t in ts if '前台 Service' in t][:1],))
    s0.shot('26_final_state')
    log('== stage0g 结束 ==')


if __name__ == '__main__':
    main()
