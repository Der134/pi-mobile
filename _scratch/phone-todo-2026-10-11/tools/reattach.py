# -*- coding: utf-8 -*-
"""手机：重装引擎资产（assetVersion 7 → 9）并复核扩展命令/新功能，为零成本。"""
import os
import sys
import time

TOOLS = r'F:\workspace\pi-mobile\_scratch\phone-closeout-2026-10-10\tools'
sys.path.insert(0, TOOLS)
import ph  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\phone-todo-2026-10-11'
LOG = os.path.join(OUT, 'reattach_assets.txt')
NAV = {'引擎': (180, 2924), '聊天': (900, 2924), '设置': (1260, 2924)}


def log(m):
    line = str(m)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def tap_text(needle, tag, exact=False):
    xml = ph.dump(tag)
    hits = [n for n in ph.nodes(xml)
            if ((n.get('content-desc') or '').strip() == needle if exact
                else needle in (n.get('content-desc') or ''))
            and n.get('clickable') == 'true']
    if not hits:
        return False
    ph.tap(hits[0]['cx'], hits[0]['cy'], wait=2.5)
    return True


def main():
    ph.keep_awake(True)
    ph.wake_launch()
    time.sleep(4)
    ph.tap(*NAV['引擎'], wait=2.5)
    ts = texts(ph.dump('ra0'))
    log('起始横幅 = %r' % ([t[:80] for t in ts if '资产' in t][:1],))
    # 停引擎
    if tap_text('停止引擎', 'ra_stop'):
        log('已点停止引擎')
    for i in range(20):
        time.sleep(2)
        if not any('运行中' in t and '前台 Service' in t for t in texts(ph.dump('ra_w%d' % i))):
            log('引擎已停')
            break
    # 重装引擎资产
    ok = tap_text('重装引擎资产', 'ra_reinstall')
    log('点重装引擎资产 = %s' % ok)
    time.sleep(3)
    ts = texts(ph.dump('ra_msg'))
    log('重装反馈 = %r' % ([t[:100] for t in ts if any(k in t for k in ('重装', '资产', '完成', '失败'))][:3],))
    # 启动引擎
    if tap_text('启动引擎', 'ra_start'):
        log('已点启动引擎')
    for i in range(40):
        time.sleep(3)
        tsi = texts(ph.dump('ra_run%d' % i))
        if any('运行中' in t and '前台 Service' in t for t in tsi):
            log('引擎运行中（第 %d 轮）' % i)
            log('过期横幅 = %r' % ([t[:80] for t in tsi if '资产已过期' in t][:1],))
            log('扩展卡 = %r' % ([t[:140] for t in tsi if '扩展命令' in t][:1],))
            break
    ph.shot('310_phone_assets')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
