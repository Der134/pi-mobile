# -*- coding: utf-8 -*-
"""手机端清理残留测试 MCP 服务器 probe-oauth-phone（退出登录 → 删除 → 复核空态）。

安全门：每步先断言前台 = com.pipocket.pipoc。
输出：<OUT>/cleanup.txt + shots/cleanup_*.png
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
NAME = 'probe-oauth-phone'


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def by_prefix(xml, prefix, clickable=None):
    for n in ph.nodes(xml):
        if clickable is not None and (n.get('clickable') == 'true') != clickable:
            continue
        if (n.get('content-desc') or '').startswith(prefix):
            return n
    return None


def open_hub():
    xml = ph.dump('cu_nav0')
    for i in range(16):
        hit = by_prefix(xml, 'MCP 服务器')
        if hit:
            ph.tap(hit['cx'], hit['cy'], 2.4)
            ph.assert_foreground('cu-hub')
            d = ph.dump('cu_hub')
            if 'MCP 服务器管理' in d:
                return d
            ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
            xml = ph.dump('cu_nav_re')
            hit = by_prefix(xml, 'MCP 服务器')
            if hit:
                ph.tap(hit['cx'], hit['cy'], 2.4)
                d = ph.dump('cu_hub')
                if 'MCP 服务器管理' in d:
                    return d
            continue
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
        xml = ph.dump('cu_nav%d' % (i + 1))
    return None


def tap_button(xml, label, exclude_box=None):
    for n in ph.nodes(xml):
        if n.get('clickable') != 'true':
            continue
        if exclude_box and n['box'] == exclude_box:
            continue
        blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
        if label in blob:
            log('  tap %s box=%s desc=%r' % (label, n['box'], (n.get('content-desc') or '')[:50]))
            ph.tap(n['cx'], n['cy'], 1.6)
            return n
    return None


def main():
    log('=== 清理 %s %s ===' % (NAME, time.strftime('%Y-%m-%d %H:%M:%S')))
    log('foreground = %s' % ph.assert_foreground('cleanup'))
    ph.keep_awake(True)
    xml = open_hub()
    if xml is None:
        log('FAIL: 未进入 MCP 管理页')
        return
    if NAME not in xml:
        log('目标服务器已不在列表（无需清理）')
        return
    # 1) 退出登录（先清 OAuth 凭证；删除对话框也这么建议）
    log('[1] 退出登录')
    n = tap_button(xml, '退出登录')
    if n:
        time.sleep(3.5)
        xml = ph.dump('cu_after_logout')
        log('    退出登录后列表含 %s: %s' % (NAME, NAME in xml))
    # 2) 删除（卡片按钮）
    log('[2] 删除')
    card_del = None
    for nd in ph.nodes(xml):
        if nd.get('clickable') == 'true' and (nd.get('content-desc') or '').strip() == '删除':
            card_del = nd
            break
    if card_del is None:
        log('FAIL: 未找到卡片「删除」按钮')
        return
    log('  卡片删除按钮 box=%s' % (card_del['box'],))
    ph.tap(card_del['cx'], card_del['cy'], 1.6)
    dlg = ph.dump('cu_dialog')
    dlg_btn = tap_button(dlg, '删除', exclude_box=card_del['box'])
    if dlg_btn is None:
        log('FAIL: 确认弹层「删除」未找到')
        return
    log('  已确认删除，等引擎重启…')
    time.sleep(9)
    ph.assert_foreground('cu-after-delete')
    xml = open_hub()
    ok_empty = xml is not None and '未配置 MCP 服务器' in xml
    log('[3] 删除后列表回空态: %s' % ok_empty)
    log('    剩余含 %s: %s' % (NAME, (xml or '').count(NAME)))
    img = ph.shot('cleanup_empty')
    log('    shot=shots/cleanup_empty.png nonwhite=%.4f' % ph.nonwhite(img))
    with io.open(os.path.join(OUT, 'cleanup.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
