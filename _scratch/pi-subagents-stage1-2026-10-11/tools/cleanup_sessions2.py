# -*- coding: utf-8 -*-
"""清理本轮探针会话：长按（swipe 同点 900ms）→ 删除 → 确认；按谓词匹配。"""
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage0-2026-10-11\tools')
import pi  # noqa: E402
import stage0_verify as s0  # noqa: E402

LOG = r'F:\workspace\pi-mobile\_scratch\pi-subagents-stage1-2026-10-11\cleanup_session.txt'


def log(m):
    line = str(m)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def rows(xml):
    out = []
    for n in pi.nodes(xml):
        if n.get('clickable') != 'true':
            continue
        d = n.get('content-desc') or ''
        if '今天 ' in d or 'subagent-scout-' in d:
            out.append(n)
    return out


def main():
    pi.keep_awake(True)
    s0.goto_rail('会话')
    for step in range(6):
        x = pi.dump('cs_%02d' % step)
        rs = rows(x)
        log('第%d轮 候选 = %r' % (step, [((r.get('content-desc') or '').split('\n')[0][:60]) for r in rs]))
        if not rs:
            break
        r = sorted(rs, key=lambda n: n['cy'])[0]
        x1, y1, x2, y2 = r['box']
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        pi.sh('input', 'swipe', str(cx), str(cy), str(cx), str(cy), '900')
        time.sleep(1.5)
        xm = pi.dump('csm_%02d' % step)
        menu = [t for t in s0.texts(xm) if '删除' in t]
        if not menu:
            log('  长按未出菜单，跳过该行')
            pi.sh('input', 'keyevent', '111')
            time.sleep(0.5)
            continue
        d = s0.find(xm, '删除', clickable=True)
        pi.tap(d[0]['cx'], d[0]['cy'], wait=1.5)
        xc = pi.dump('csc_%02d' % step)
        btn = s0.find(xc, '删除', clickable=True) or s0.find(xc, '确定', clickable=True)
        txt = [t[:30] for t in s0.texts(xc) if ('删除' in t or '取消' in t)][:3]
        log('  确认弹层 = %r' % (txt,))
        if btn:
            pi.tap(btn[0]['cx'], btn[0]['cy'], wait=2.0)
        time.sleep(2)
    x = pi.dump('cs_final')
    log('清理后剩余 = %r' % ([((n.get('content-desc') or '').split('\n')[0][:60])
                              for n in pi.nodes(x) if n.get('clickable') == 'true'
                              and ('今天' in (n.get('content-desc') or '') or 'subagent' in (n.get('content-desc') or ''))],))


if __name__ == '__main__':
    main()
