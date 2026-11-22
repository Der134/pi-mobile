# -*- coding: utf-8 -*-
"""手机收尾：v9 资产已重装 ⇒ 重启引擎让其生效 → 校验扩展命令数 → 串跑 B8（ISSUE-065）与清理。"""
import os
import subprocess
import sys
import time

TOOLS = r'F:\workspace\pi-mobile\_scratch\phone-closeout-2026-10-10\tools'
sys.path.insert(0, TOOLS)
import ph  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\phone-todo-2026-10-11'
LOG = os.path.join(OUT, 'finish.txt')
NAV = {'引擎': (180, 2924), '聊天': (900, 2924), '设置': (1260, 2924)}


def log(m):
    line = str(m)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def nodes(tag):
    for _ in range(3):
        try:
            return ph.nodes(ph.dump(tag))
        except Exception:
            time.sleep(1)
    return []


def tap_label(label, tag):
    for n in nodes(tag):
        if (n.get('content-desc') or '').strip() == label and n.get('clickable') == 'true':
            ph.tap(n['cx'], n['cy'], wait=2.5)
            return True
    return False


def ext_count(tag):
    for n in nodes(tag):
        d = n.get('content-desc') or ''
        if '扩展命令' in d:
            import re
            m = re.search(r'扩展命令\s*×(\d+)', d)
            if m:
                return int(m.group(1)), d.replace('\n', ' | ')[:150]
    return None, None


def main():
    if ph.PKG not in ph.focused():
        log('安全门拒绝：前台非本 App')
        return
    ph.keep_awake(True)
    ph.tap(*NAV['引擎'], wait=2.5)
    log('起始：扩展命令 = %r' % (ext_count('f0'),))
    if tap_label('停止引擎', 'f_stop'):
        log('已点停止引擎')
    for i in range(20):
        time.sleep(2)
        if not any('运行中' in (n.get('content-desc') or '') for n in nodes('f_w%d' % i)):
            log('引擎已停')
            break
    if tap_label('启动引擎', 'f_start') or tap_label('强制重启', 'f_restart'):
        log('已点启动/强制重启')
    ok = False
    for i in range(40):
        time.sleep(3)
        ns = nodes('f_run%d' % i)
        if any('运行中' in (n.get('content-desc') or '') and '前台 Service' in (n.get('content-desc') or '') for n in ns):
            ok = True
            break
    cnt, card = ext_count('f_card')
    banner = [ (n.get('content-desc') or '') for n in nodes('f_b') if '资产已过期' in (n.get('content-desc') or '') ]
    log('引擎运行中 = %s；扩展命令 ×%s' % (ok, cnt))
    log('扩展卡 = %r' % (card,))
    log('过期横幅 = %r' % ([b[:70] for b in banner[:1]],))
    ph.shot('340_phone_after_restart')
    if not ok or cnt is None or cnt <= 2:
        log('v9 资产未生效（扩展命令仍 %s）⇒ 不进 B8' % cnt)
        return
    log('v9 资产已生效 ⇒ 串跑 B8')
    for name in ('b8b.py', 'b8_cleanup.py'):
        p = subprocess.run([sys.executable, os.path.join(TOOLS, name)],
                           capture_output=True, text=True, timeout=1800)
        tail = (p.stdout or '').strip().splitlines()[-10:]
        log('--- %s rc=%s ---' % (name, p.returncode))
        for t in tail:
            log('   ' + t[:160])
        if p.stderr:
            log('   stderr=%r' % p.stderr.strip().splitlines()[-3:])
    log('=== 手机收尾结束 ===')


if __name__ == '__main__':
    main()
