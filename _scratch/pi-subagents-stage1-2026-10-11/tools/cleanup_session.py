# -*- coding: utf-8 -*-
"""删除本轮 scout 探针会话（长按 → 删除 → 确认）。"""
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


def main():
    pi.keep_awake(True)
    pi.awake_foreground()
    s0.goto_rail('会话')
    x = pi.dump('cs0')
    ts = s0.texts(x)
    log('会话页文本 = %r' % ([t[:70] for t in ts[:10]],))
    # 找到会话行（含 '轮' 或 'tok' 的卡片，或最新一条会话项）
    rows = [n for n in pi.nodes(x) if n.get('clickable') == 'true'
            and ('轮' in (n.get('content-desc') or '') or 'tok' in (n.get('content-desc') or ''))]
    log('候选行数 = %d' % len(rows))
    if not rows:
        log('未找到会话行'); return
    r = sorted(rows, key=lambda n: n['cy'])[0]
    log('长按行 = %r' % (r['box'],))
    x1, y1, x2, y2 = r['box']
    pi.sh('input', 'swipe', str((x1 + x2) // 2), str((y1 + y2) // 2),
          str((x1 + x2) // 2), str((y1 + y2) // 2), '900')
    time.sleep(1.5)
    x2d = pi.dump('cs1')
    menu = [t for t in s0.texts(x2d) if ('删除' in t or '重命名' in t or '克隆' in t or '导出' in t)]
    log('长按菜单 = %r' % (menu[:6],))
    dele = s0.find(x2d, '删除', clickable=True)
    if not dele:
        log('无删除项（可能长按未生效）'); return
    pi.tap(dele[0]['cx'], dele[0]['cy'], wait=1.5)
    xc = pi.dump('cs2')
    confirm = [t for t in s0.texts(xc) if '删除' in t or '确定' in t or '取消' in t]
    log('确认弹层 = %r' % (confirm[:5],))
    btn = s0.find(xc, '删除', clickable=True) or s0.find(xc, '确定', clickable=True)
    if btn:
        pi.tap(btn[0]['cx'], btn[0]['cy'], wait=2.0)
    time.sleep(2)
    log('删除后会话页 = %r' % ([t[:70] for t in s0.texts(pi.dump('cs3'))[:8]],))


if __name__ == '__main__':
    main()
