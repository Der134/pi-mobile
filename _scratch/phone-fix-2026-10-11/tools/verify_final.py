# -*- coding: utf-8 -*-
"""手机端收口复验：① MCP 列表空态（正确导航）；② 引擎重启后日志/UI 无 MCP 黄字。

输出：<OUT>/verify_final.txt + shots/final_*.png
"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\phone-closeout-2026-10-10\tools')
import ph  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\phone-fix-2026-10-11'
ph.OUT = OUT
ph.SHOTS = os.path.join(OUT, 'shots')
os.makedirs(ph.SHOTS, exist_ok=True)
LOG = []
BAD = ('MCP servers need attention', 'probe-oauth-phone')


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def tap_nav(label):
    xml = ph.dump('nav_%s' % label)
    for n in ph.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            ph.tap(n['cx'], n['cy'], 2.0)
            return True
    return False


def open_hub_from_settings():
    tap_nav('设置')
    xml = ph.dump('vf_set')
    for i in range(16):
        hit = None
        for n in ph.nodes(xml):
            if (n.get('content-desc') or '').startswith('MCP 服务器'):
                hit = n
                break
        if hit:
            ph.tap(hit['cx'], hit['cy'], 2.4)
            ph.assert_foreground('vf-hub')
            d = ph.dump('vf_hub')
            if 'MCP 服务器管理' in d:
                return d
            ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
            xml = ph.dump('vf_set_re')
            continue
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
        xml = ph.dump('vf_set%d' % (i + 1))
    return None


def main():
    log('=== 手机收口复验 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    log('foreground = %s' % ph.assert_foreground('vf'))
    ph.keep_awake(True)
    # ① MCP 空态
    xml = open_hub_from_settings()
    empty = '未配置 MCP 服务器' in (xml or '')
    log('[1] MCP 管理页空态 = %s；含 probe-oauth-phone = %s' % (empty, 'probe-oauth-phone' in (xml or '')))
    img = ph.shot('final_mcp_empty')
    log('    shot=final_mcp_empty.png nonwhite=%.4f' % ph.nonwhite(img))
    # ② 引擎页：强重启一次，读日志尾
    tap_nav('引擎')
    xml = ph.dump('vf_engine')
    log('[2] 引擎页节点数 = %d' % len(ph.nodes(xml)))
    # 点击「强制重启」若存在
    for n in ph.nodes(xml):
        if n.get('clickable') == 'true' and '强制重启' in ((n.get('content-desc') or '') + (n.get('text') or '')):
            log('    点「强制重启」box=%s' % (n['box'],))
            ph.tap(n['cx'], n['cy'], 1.5)
            # 可能的确认弹层
            d = ph.dump('vf_confirm')
            for m in ph.nodes(d):
                if m.get('clickable') == 'true' and ('确认' in (m.get('content-desc') or '') + (m.get('text') or '')):
                    ph.tap(m['cx'], m['cy'], 1.5)
                    break
            break
    hits = 0
    for i in range(14):
        time.sleep(1.0)
        d = ph.dump('vf_t%02d' % i)
        bad = [k for k in BAD if k in d]
        if bad:
            hits += 1
            log('    第 %02d 秒 命中 %s' % (i, bad))
    log('[3] 14s 采样命中黄字次数 = %d' % hits)
    img = ph.shot('final_engine_after_restart')
    log('    shot=final_engine_after_restart.png nonwhite=%.4f' % ph.nonwhite(img))
    log('    终态前台 = %s' % ph.focused())
    with io.open(os.path.join(OUT, 'verify_final.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
