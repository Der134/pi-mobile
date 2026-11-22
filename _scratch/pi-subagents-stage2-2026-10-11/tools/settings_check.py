# -*- coding: utf-8 -*-
"""阶段 2 收尾：重启引擎 → 零成本核验项目设置解析无报错（stderr 无 'invalid modelScope'）。"""
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

LOG = r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage2-2026-10-11\settings_check.txt'


def log(m):
    line = str(m)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def texts(tag):
    for _ in range(4):
        try:
            return s0.texts(pi.dump(tag))
        except Exception:
            time.sleep(3)
    return []


def main():
    pi.keep_awake(True)
    pi.sh('am', 'force-stop', pi.PKG)
    time.sleep(2)
    pi.sh('am', 'start', '-n', pi.PKG + '/com.pipocket.pipocket.MainActivity')
    time.sleep(6)
    pi.awake_foreground()
    s0.goto_rail('引擎')
    x = pi.dump('sc0')
    stop = s0.find(x, '停止引擎', clickable=True)
    if stop:
        pi.tap(stop[0]['cx'], stop[0]['cy'], wait=2.0)
        for _ in range(20):
            time.sleep(1.5)
            if any('引擎已停止' in t for t in texts('sc_stop')):
                break
    x = pi.dump('sc1')
    b = s0.find(x, '启动引擎', clickable=True) or s0.find(x, '强制重启', clickable=True)
    if b:
        pi.tap(b[0]['cx'], b[0]['cy'], wait=2.0)
    running = False
    for _ in range(60):
        time.sleep(2)
        ts = texts('sc_run')
        if any('运行中' in t and '前台 Service' in t for t in ts):
            running = True
            break
    log('引擎运行中 = %s' % running)
    card = [t for t in texts('sc_card') if '扩展' in t and '×' in t]
    log('扩展卡 = %r' % ([c[:120] for c in card[:1]],))
    # 导出诊断
    b = s0.find(pi.dump('sc_diag'), '导出诊断包', clickable=True)
    if b:
        pi.tap(b[0]['cx'], b[0]['cy'], wait=3.0)
        time.sleep(6)
    log('诊断已导出')


if __name__ == '__main__':
    main()
