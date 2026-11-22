# -*- coding: utf-8 -*-
"""手机冒烟（v1.2.49 / 238，零成本）：引擎启动 + 新功能窄屏上屏 + 版本/哈希核对。"""
import os
import subprocess
import sys
import time

TOOLS = r'F:\workspace\pi-mobile\_scratch\phone-closeout-2026-10-10\tools'
sys.path.insert(0, TOOLS)
import ph  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\phone-todo-2026-10-11'
os.makedirs(os.path.join(OUT, 'shots'), exist_ok=True)
LOG = os.path.join(OUT, 'smoke.txt')
NAV = {'引擎': (180, 2924), '聊天': (900, 2924), '设置': (1260, 2924)}


def log(m):
    line = str(m)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def shot(name):
    return ph.shot(name)


def main():
    ph.keep_awake(True) if hasattr(ph, 'keep_awake') else None
    ph.wake_launch()
    time.sleep(4)
    # 版本
    r = subprocess.run([ph.ADB, '-s', ph.SERIAL, 'shell', 'dumpsys', 'package', ph.PKG],
                       capture_output=True, text=True, timeout=60)
    ver = [l.strip() for l in r.stdout.splitlines() if 'versionName' in l or 'versionCode' in l][:2]
    log('版本 = %r' % ver)
    # 引擎页
    ph.tap(*NAV['引擎'], wait=2.5)
    xml = ph.dump('sm_engine0')
    ts = texts(xml)
    log('引擎页首屏 = %r' % ([t[:90] for t in ts if any(k in t for k in ('引擎', '运行中', '启动引擎', '停止引擎'))][:6],))
    start = [n for n in ph.nodes(xml) if (n.get('content-desc') or '').strip() == '启动引擎']
    if start:
        ph.tap(start[0]['cx'], start[0]['cy'], wait=3.0)
    ok = False
    for i in range(40):
        time.sleep(3)
        ts = texts(ph.dump('sm_engine_%02d' % i))
        if any('运行中' in t and '前台 Service' in t for t in ts):
            ok = True
            log('引擎运行中（第 %d 轮）' % i)
            log('扩展卡 = %r' % ([t[:130] for t in ts if '扩展命令' in t][:1],))
            break
    log('引擎启动 = %s' % ok)
    shot('300_phone_engine')
    if not ok:
        return
    # 聊天页：模型芯片 + 团队面板（新功能窄屏）
    ph.tap(*NAV['聊天'], wait=2.5)
    ts = texts(ph.dump('sm_chat'))
    log('聊天页 = %r' % ([t[:70] for t in ts if ' · ' in t and any(k in t for k in ('deepseek', 'opencode'))][:2],))
    log('启动提示 = %r' % ([t[:70] for t in ts if '引擎已就绪' in t][:1],))
    shot('301_phone_chat')
    # 团队面板
    pill = [n for n in ph.nodes(ph.dump('sm_pill')) if '智能体团队' in (n.get('content-desc') or '')
            and n.get('clickable') == 'true']
    if pill:
        ph.tap(pill[0]['cx'], pill[0]['cy'], wait=2.0)
        ts2 = texts(ph.dump('sm_sheet'))
        log('团队面板分区 = %r' % ([t[:60] for t in ts2 if t.startswith(('委派运行', '后台运行', '历史委派', '子代理设置', '角色视图'))][:5],))
        shot('302_phone_sheet')
        ph.sh('input', 'keyevent', '111')
    log('=== 手机冒烟结束 ===')


if __name__ == '__main__':
    main()
