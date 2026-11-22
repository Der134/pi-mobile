# -*- coding: utf-8 -*-
"""阶段 0-c：资产重装（点按钮区域）+ 正确清空/登记扩展 + 引擎启动 + /uidemo2（零 token）。"""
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
LOG = os.path.join(OUT, 'stage0c.txt')
FIXTURE = r'F:\workspace\pi-mobile\pipocket\fixtures\uidemo2.ts'
REMOTE_DIR = '/sdcard/Download/pipocket-ext'
REMOTE = REMOTE_DIR + '/uidemo2.ts'


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def keyevent_text(s):
    """逐字符 keyevent 输入（绕开 IME 污染）。"""
    for c in s:
        if 'a' <= c <= 'z':
            code = 29 + (ord(c) - ord('a'))
        elif '0' <= c <= '9':
            code = 7 + (ord(c) - ord('0'))
        elif c == '/':
            code = 76
        elif c == '.':
            code = 56
        elif c == '-':
            code = 69
        else:
            continue
        pi.sh('input', 'keyevent', str(code))
        time.sleep(0.02)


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


def clear_editor(tag):
    fields, val = editor_value(tag)
    log('%s 清空前值 = %r' % (tag, val))
    if not fields:
        return False
    pi.tap(fields[0]['cx'], fields[0]['cy'], wait=1.2)
    x = pi.dump(tag + '_focus')
    f2 = [n for n in pi.nodes(x) if (n.get('class') or '').endswith('EditText')]
    focused = f2[0].get('focused') if f2 else '?'
    pi.sh('input', 'keyevent', '123')          # MOVE_END
    for _ in range(240):
        pi.sh('input', 'keyevent', 'KEYCODE_DEL')
    pi.sh('input', 'keyevent', '111')
    time.sleep(1.0)
    _, val2 = editor_value(tag + '_after_del')
    log('%s focused=%s 清空后值 = %r' % (tag, focused, val2))
    s = s0.find(pi.dump(tag + '_save'), '保存', clickable=True)
    if s:
        pi.tap(s[0]['cx'], s[0]['cy'], wait=2.0)
    row2 = open_editor(tag + '_reopen')
    log('%s 复开行 = %r' % (tag, (row2.get('content-desc') or '').replace('\n', '/') if row2 else None))
    if row2 and '0 项' in (row2.get('content-desc') or ''):
        # 关掉编辑器
        pi.sh('input', 'keyevent', '111')
        cancel = s0.find(pi.dump(tag + '_close'), '取消', clickable=True)
        if cancel:
            pi.tap(cancel[0]['cx'], cancel[0]['cy'], wait=1.5)
        return True
    return False


def install_assets():
    s0.goto_rail('引擎')
    xml = pi.dump('c_engine_before')
    hero = None
    for n in pi.nodes(xml):
        d = n.get('content-desc') or ''
        if '前台 Service' in d and '资产' in d:
            hero = n
            break
    log('hero 卡 = %r' % (hero['box'] if hero else None,))
    if not hero:
        return False
    x1, y1, x2, y2 = hero['box']
    tx = x2 - 170          # 按钮在卡片右端
    ty = (y1 + y2) // 2
    pi.tap(tx, ty, wait=2.0)
    done = False
    for i in range(100):
        time.sleep(2)
        x = pi.dump('c_asset_%02d' % i)
        ts = s0.texts(x)
        msg = [t for t in ts if ('重装中' in t or '解压中' in t or '已解压' in t
                                 or '安装完成' in t or '失败:' in t)]
        banner = [t for t in ts if '引擎资产已过期' in t]
        if i % 5 == 0 or msg:
            log('轮询%02d msg=%r banner=%s' % (i, [m[:60] for m in msg[:1]], bool(banner)))
        if msg and ('安装完成' in msg[0] or msg[0].startswith('失败')):
            done = (msg[0] == '安装完成，可以启动引擎了')
            break
        if not banner and i >= 2:
            done = True
            break
    log('资产重装 = %s' % done)
    s0.shot('11_asset_done')
    return done


def register_ext():
    open_editor('reg')
    fields, _ = editor_value('reg_open')
    if not fields:
        return False
    pi.tap(fields[0]['cx'], fields[0]['cy'], wait=1.2)
    keyevent_text(REMOTE)
    pi.sh('input', 'keyevent', '111')
    time.sleep(1.0)
    _, val = editor_value('reg_typed')
    log('登记输入值 = %r' % val)
    ok = any(REMOTE in (v or '') for v in val)
    if not ok:
        log('输入与目标不一致，放弃保存')
        return False
    s = s0.find(pi.dump('reg_save'), '保存', clickable=True)
    if s:
        pi.tap(s[0]['cx'], s[0]['cy'], wait=2.0)
    row = open_editor('reg_check')
    log('登记后行 = %r' % ((row.get('content-desc') or '').replace('\n', '/') if row else None))
    pi.sh('input', 'keyevent', '111')
    cancel = s0.find(pi.dump('reg_close'), '取消', clickable=True)
    if cancel:
        pi.tap(cancel[0]['cx'], cancel[0]['cy'], wait=1.5)
    return bool(row and '1 项' in (row.get('content-desc') or ''))


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    pi.sh('am', 'force-stop', pi.PKG)
    time.sleep(2)
    pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
    time.sleep(6)
    pi.awake_foreground()

    # 0) 先清掉乱码登记（防引擎起来后崩）
    open_editor('clear0')
    cleared = clear_editor('clear0')
    log('乱码登记已清 = %s' % cleared)

    # 1) 重装资产
    inst = install_assets()
    if not inst:
        log('资产重装未完成，终止')
        return

    # 2) 推夹具 + 登记
    pi.sh('mkdir', '-p', REMOTE_DIR)
    r = subprocess.run([pi.ADB, '-s', pi.SERIAL, 'push', FIXTURE, REMOTE],
                       capture_output=True, timeout=120)
    log('推送夹具 rc=%d' % r.returncode)
    reg = register_ext()
    log('扩展登记 = %s' % reg)
    if not reg:
        log('登记失败，终止')
        return

    # 3) 启动引擎
    s0.goto_rail('引擎')
    xml = pi.dump('start_engine')
    b = s0.find(xml, '启动引擎', clickable=True) or s0.find(xml, '强制重启', clickable=True)
    if b:
        pi.tap(b[0]['cx'], b[0]['cy'], wait=2.0)
    running = False
    for i in range(60):
        time.sleep(2)
        x = pi.dump('run_wait_%02d' % i)
        ts = s0.texts(x)
        if any('运行中' in t and '前台 Service' in t for t in ts):
            running = True
            break
        if any('引擎异常' in t for t in ts):
            log('引擎异常 = %r' % [t[:120] for t in ts if '引擎异常' in t][:1])
            break
    log('引擎运行中 = %s' % running)
    s0.shot('12_engine_running')
    if not running:
        return

    card = [t for t in s0.texts(pi.dump('card_now')) if '扩展' in t and '×' in t]
    log('扩展徽标 = %r' % card[:3])

    # 4) /uidemo2
    s0.goto_rail('聊天')
    xc = pi.dump('chat_now')
    comp = [n for n in pi.nodes(xc) if (n.get('class') or '').endswith('EditText')]
    if comp:
        pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
        keyevent_text('/uidemo2')
        time.sleep(0.5)
        pi.sh('input', 'keyevent', '66')
        time.sleep(7)
        pi.sh('input', 'keyevent', '111')
        time.sleep(0.6)
        xe = s0.goto_rail('引擎')
        card = [t for t in s0.texts(xe) if ('TITLE-MARKER' in t or 'W1-line' in t or 'K1-状态' in t)]
        log('写入后引擎卡 = %r' % card[:3])
        s0.shot('13_card_written')
        s0.goto_rail('聊天')
        cancel = s0.find(pi.dump('dlg'), '取消', clickable=True)
        if cancel:
            pi.tap(cancel[0]['cx'], cancel[0]['cy'], wait=1.5)
        time.sleep(5)
        xe = s0.goto_rail('引擎')
        cleared_card = [t for t in s0.texts(xe) if ('TITLE-MARKER' in t or 'W1-line' in t or 'K1-状态' in t)]
        log('清除后引擎卡 = %r' % cleared_card[:3])
        s0.shot('14_card_cleared')

    # 5) 清理
    open_editor('cleanup')
    clear_editor('cleanup')
    subprocess.run([pi.ADB, '-s', pi.SERIAL, 'shell', 'rm', '-rf', REMOTE_DIR],
                   capture_output=True, timeout=60)
    log('清理完成')
    log('== stage0c 结束 ==')


if __name__ == '__main__':
    main()
