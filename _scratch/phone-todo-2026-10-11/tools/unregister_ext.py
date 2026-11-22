# -*- coding: utf-8 -*-
"""撤扩展登记（点登记行的垃圾桶）→ 强制重启引擎 → 复核 扩展 ×0 / 扩展命令 ×2 / 无过期横幅。"""
import os
import sys
import time

TOOLS = r'F:\workspace\pi-mobile\_scratch\phone-closeout-2026-10-10\tools'
sys.path.insert(0, TOOLS)
import ph  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\phone-todo-2026-10-11'
LOG = os.path.join(OUT, 'unregister.txt')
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


def summary(tag):
    for n in nodes(tag):
        d = n.get('content-desc') or ''
        if '已加载扩展与技能' in d:
            return d.replace('\n', ' | ')[:150]
    return '?'


def tap_label(label, tag, exact=True):
    for n in nodes(tag):
        d = (n.get('content-desc') or '').strip()
        if (d == label if exact else label in d) and n.get('clickable') == 'true':
            ph.tap(n['cx'], n['cy'], wait=2.2)
            return True
    return False


def main():
    if ph.PKG not in ph.focused():
        log('安全门拒绝：前台非本 App')
        return
    ph.keep_awake(True)
    # 设置页 → 扩展卡 → 垃圾桶
    ph.tap(*NAV['设置'], wait=2.5)
    hit = None
    for i in range(10):
        ns = nodes('u_%02d' % i)
        for n in ns:
            d = n.get('content-desc') or ''
            if 'uidemo2' in d and n.get('clickable') == 'true':
                hit = n
                break
        if hit:
            break
        ph.swipe(720, 2400, 720, 1200, ms=350, wait=0.9)
    if not hit:
        log('扩展登记行未找到')
        return
    x1, y1, x2, y2 = hit['box']
    log('登记行 box=%s ⇒ 点右侧垃圾桶 (%d,%d)' % (hit['box'], x2 - 60, y1 + 60))
    ph.tap(x2 - 60, y1 + 60, wait=2.0)
    ts = [n.get('content-desc') or '' for n in nodes('u_dlg')]
    dlg = [t for t in ts if any(k in t for k in ('删除', '移除', '确认', '取消'))]
    log('弹层 = %r' % ([d[:60] for d in dlg[:3]],))
    for label in ('删除', '移除', '确认', '确定'):
        if tap_label(label, 'u_confirm', exact=False):
            log('已点 %s' % label)
            break
    time.sleep(2)
    still = [n.get('content-desc') or '' for n in nodes('u_after') if 'uidemo2' in (n.get('content-desc') or '')]
    log('撤登记后仍见 uidemo2 = %s' % bool(still))
    # 强制重启引擎
    ph.tap(*NAV['引擎'], wait=2.5)
    if tap_label('强制重启', 'u_restart', exact=True):
        log('已点强制重启')
        time.sleep(2)
        for label in ('重启', '确定', '确认'):
            if tap_label(label, 'u_rconf', exact=False):
                log('已确认 %s' % label)
                break
    for i in range(40):
        time.sleep(3)
        ns = nodes('u_run%d' % i)
        if any('运行中' in (n.get('content-desc') or '') and '前台 Service' in (n.get('content-desc') or '') for n in ns):
            log('引擎运行中（第 %d 轮）' % i)
            break
    log('扩展卡 = %r' % (summary('u_card'),))
    banner = [n.get('content-desc') or '' for n in nodes('u_ban') if '资产已过期' in (n.get('content-desc') or '')]
    log('过期横幅 = %r' % ([b[:60] for b in banner[:1]],))
    ph.shot('360_phone_after_unregister')
    log('=== 撤登记结束 ===')


if __name__ == '__main__':
    main()
