# -*- coding: utf-8 -*-
"""平板：关掉遗留选择器 → 设置→内置工具（只读读回）+ 定位聊天输入框/停止键。"""
import io
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\phone-fix-2026-10-11\tools')
import th  # noqa: E402

th.OUT = r'F:\workspace\pi-mobile\_scratch\pi110-2026-10-11'
th.pi.SHOTS = os.path.join(th.OUT, 'shots')
os.makedirs(th.pi.SHOTS, exist_ok=True)
LOG = []


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def tap_rail(label, wait=2.2):
    xml = th.pi.dump('tc_nav_%s' % label)
    for n in th.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            th.tap(n, wait)
            return True
    return False


def main():
    log('=== 工具页只读 + 定位 %s ===' % time.strftime('%H:%M:%S'))
    log('foreground = %s' % th.assert_fg('tools-check'))
    # 关掉可能遗留的选择器
    xml = th.pi.dump('tc0')
    if 'Scrim' in xml or 'claude-haiku-5-5' in xml:
        log('  检测到遗留选择器 ⇒ 点空白处关闭')
        th.pi.tap(1068, 120, 1.5)
    if not tap_rail('设置'):
        log('FAIL: 设置 rail 不可点')
        return
    xml = th.pi.dump('tc_set')
    hit = None
    for i in range(14):
        for n in th.nodes(xml):
            if (n.get('content-desc') or '').startswith('内置工具'):
                hit = n
                break
        if hit:
            break
        th.swipe(1430, 2500, 1430, 1200, 400, 0.8)
        xml = th.pi.dump('tc_set%d' % (i + 1))
    if hit is None:
        log('FAIL: 未找到内置工具卡')
    else:
        log('内置工具卡 box=%s' % (hit['box'],))
        th.tap(hit, 2.0)
        d = th.pi.dump('tc_tools')
        rows = []
        for n in th.nodes(d):
            blob = ((n.get('content-desc') or '') + '\n' + (n.get('text') or '')).strip()
            if n.get('clickable') == 'true' and any(
                    k in blob for k in ('read', 'bash', 'edit', 'write', 'grep', 'find', 'ls',
                                        'codemode', 'tool_search', 'powershell')):
                rows.append((n['box'], n.get('checked'), blob.replace('\n', ' | ')[:70]))
        log('  工具可点行=%d' % len(rows))
        for b, c, blob in rows:
            log('    %s checked=%s %r' % (b, c, blob))
        for n in th.nodes(d):
            blob = (n.get('content-desc') or '')
            if '关闭中的工具' in blob or '默认工具' in blob:
                log('  说明: %r' % blob.replace('\n', ' | ')[:180])
        img = th.pi.shot('tools_readonly.png')
        log('  shot=tools_readonly.png nonwhite=%.4f' % th.pi.nonwhite(img))
    # 定位聊天 composer / 停止键（供付费取证复用）
    tap_rail('聊天')
    d = th.pi.dump('tc_chat')
    for n in th.nodes(d):
        cls = n.get('class') or ''
        hint = n.get('hint') or ''
        if 'EditText' in cls or hint:
            log('  composer: box=%s class=%s hint=%r' % (n['box'], cls.split('.')[-1], hint[:40]))
        blob = (n.get('content-desc') or '') + (n.get('text') or '')
        if n.get('clickable') == 'true' and any(k in blob for k in ('发送', '停止', '中止')):
            log('  动作键: box=%s %r' % (n['box'], blob[:40]))
    with io.open(os.path.join(th.OUT, 't_tools_readonly.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
