# -*- coding: utf-8 -*-
"""平板验证：v1.2.50 下主题 02(swiss)/03(glass) 的顶部遥测条应为**三列横排**（稿 spec），并还原 21。"""
import io
import os
import subprocess
import sys
import time

TOOLS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools'
sys.path.insert(0, TOOLS)
import pi  # noqa: E402
import pick  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\theme-strip-2026-10-11'
LOG = os.path.join(OUT, 'verify.txt')
os.makedirs(os.path.join(OUT, 'shots'), exist_ok=True)
ADB = pi.ADB
SERIAL = pi.SERIAL


def log(m):
    line = str(m)
    with io.open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line.encode('ascii', 'replace').decode('ascii'))


def goto_engine():
    """rail → 引擎（坐标从 dump 现取）。"""
    xml = pi.dump('nav_engine')
    for n in pi.nodes(xml):
        d = (n.get('content-desc') or '').strip()
        if d == '引擎' and n.get('clickable') == 'true':
            pi.tap(n['cx'], n['cy'], wait=2.0)
            return True
    return False


def shot_strip(tag, theme_no):
    """引擎页顶部截图（用于目视判定三列/竖排）。"""
    goto_engine()
    time.sleep(1.5)
    img = pi.shot('%s_theme%02d_engine.png' % (tag, theme_no))
    return img


def main():
    log('=== 主题条排版验证（v1.2.50）===')
    for no, name in ((2, 'swiss'), (3, 'glass')):
        ok, how, extra = pick.select(no)
        log('选主题 %02d(%s) ⇒ ok=%s (%s)' % (no, name, ok, how))
        if not ok:
            log('  选择失败，跳过取证')
            continue
        p = shot_strip('strip', no)
        # 三列横排判据：在同一 y 带上存在 ≥3 个模块标签的节点（x 递增）
        xml = pi.dump('strip_%02d' % no)
        labels = []
        for n in pi.nodes(xml):
            d = (n.get('content-desc') or '')
            for k in ('RPC 延迟', 'APP 内存', 'MCP 节点', 'MCP 生态'):
                if k in d:
                    labels.append((k, n.get('box')))
        log('  模块节点 = %r' % (labels[:4],))
        if len(labels) >= 3:
            ys = [tuple(b)[1] for _, b in labels[:3]]
            spread = max(ys) - min(ys)
            log('  三模块 top-y 极差 = %s ⇒ %s' % (spread, '横排' if spread < 40 else '疑似竖排'))
        log('  截图 = %s' % (p if p else '?'))
    ok21, how21, _ = pick.select(21)
    log('还原主题 21 ⇒ ok=%s (%s)' % (ok21, how21))
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
