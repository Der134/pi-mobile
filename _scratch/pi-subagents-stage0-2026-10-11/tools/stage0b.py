# -*- coding: utf-8 -*-
"""阶段 0-b：正确的资产重装判定（横幅/按钮变化）+ 扩展登记复读 + 引擎启动 + /uidemo2。"""
import io
import os
import sys
import time

STAGE0_DIR = r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools'
sys.path.insert(0, STAGE0_DIR)
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

LOG = r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\stage0b.txt'


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def page_state(tag):
    xml = pi.dump(tag)
    ts = s0.texts(xml)
    banner = [t for t in ts if '引擎资产已过期' in t]
    buttons = [t for t in ts if ('重装引擎资产' in t or '安装引擎资产' in t or '安装/重装资产' in t
                                 or '启动引擎' in t or '停止引擎' in t or '强制重启' in t)]
    hero = [t for t in ts if '前台 Service' in t]
    return xml, banner, buttons, hero


def main():
    pi.keep_awake(True)
    pi.rotate('portrait')
    pi.awake_foreground()

    # A) 真正重装资产
    s0.goto_rail('引擎')
    xml, banner, buttons, hero = page_state('b_before')
    log('A 前：banner=%r buttons=%r' % (banner[:1], buttons[:4]))
    btn = s0.find(xml, '重装引擎资产', clickable=True) or s0.find(xml, '安装引擎资产', clickable=True) \
        or s0.find(xml, '安装/重装资产', clickable=True)
    if not btn:
        log('A: 资产按钮未找到')
    else:
        pi.tap(btn[0]['cx'], btn[0]['cy'], wait=2.0)
        done = False
        for i in range(60):
            time.sleep(2)
            xml, banner, buttons, hero = page_state('b_wait_%02d' % i)
            log('A 轮询%02d: banner=%r buttons=%r hero=%r' % (i, banner[:1], buttons[:3], hero[:1]))
            if not banner and not any('重装引擎资产' in b for b in buttons):
                done = True
                break
        log('A: 资产重装完成 = %s' % done)
        s0.shot('06_asset_installed')

    # B) 复读扩展登记
    s0.goto_rail('设置')
    s0.scroll_top('b_set_top')
    row, _, idx = s0.scan_down('extensions（本地扩展路径）', 'b_set_ext')
    log('B: 行=%r' % ((row.get('content-desc') or '').replace('\n', '/') if row else None))
    if row:
        pi.tap(row['cx'], row['cy'], wait=2.0)
        fields = [n for n in pi.nodes(pi.dump('b_editor'))
                  if (n.get('class') or '').endswith('EditText')]
        val = [n.get('text') for n in fields]
        log('B: 编辑器现值 = %r' % val)

    # C) 启动引擎
    s0.goto_rail('引擎')
    xml, banner, buttons, hero = page_state('c_before')
    log('C 前：buttons=%r hero=%r' % (buttons[:4], hero[:1]))
    b = s0.find(xml, '启动引擎', clickable=True) or s0.find(xml, '强制重启', clickable=True)
    if b:
        pi.tap(b[0]['cx'], b[0]['cy'], wait=2.0)
    running = False
    for i in range(50):
        time.sleep(2)
        xml, banner, buttons, hero = page_state('c_wait_%02d' % i)
        if any('运行中' in h and '前台 Service' in h for h in hero):
            running = True
            break
        if any('引擎异常' in h for h in hero):
            log('C: 引擎异常 hero=%r' % hero[:1])
            break
    log('C: 运行中 = %s' % running)
    if running:
        card = [t for t in s0.texts(xml) if '扩展' in t and '×' in t]
        log('C: 扩展卡徽标 = %r' % card[:3])
        s0.shot('07_engine_running')

    # D) /uidemo2
    if running:
        s0.goto_rail('聊天')
        xc = pi.dump('d_chat')
        comp = [n for n in pi.nodes(xc) if (n.get('class') or '').endswith('EditText')]
        log('D: composer=%s' % bool(comp))
        if comp:
            pi.tap(comp[0]['cx'], comp[0]['cy'], wait=1.2)
            pi.sh('input', 'text', '/uidemo2')
            time.sleep(0.5)
            pi.sh('input', 'keyevent', '66')
            time.sleep(7)
            pi.sh('input', 'keyevent', '111')
            time.sleep(0.6)
            xe = s0.goto_rail('引擎')
            card = [t for t in s0.texts(xe) if ('TITLE-MARKER' in t or 'W1-line' in t or 'K1-状态' in t)]
            log('D: 写入后引擎卡 = %r' % card[:3])
            s0.shot('08_card_written')
            s0.goto_rail('聊天')
            xq = pi.dump('d_confirm')
            cancel = s0.find(xq, '取消', clickable=True)
            log('D: 取消按钮=%s' % bool(cancel))
            if cancel:
                pi.tap(cancel[0]['cx'], cancel[0]['cy'], wait=1.5)
            time.sleep(5)
            xe = s0.goto_rail('引擎')
            cleared = [t for t in s0.texts(xe) if ('TITLE-MARKER' in t or 'W1-line' in t or 'K1-状态' in t)]
            log('D: 清除后引擎卡 = %r' % cleared[:3])
            s0.shot('09_card_cleared')
    log('== stage0b 结束 ==')


if __name__ == '__main__':
    main()
