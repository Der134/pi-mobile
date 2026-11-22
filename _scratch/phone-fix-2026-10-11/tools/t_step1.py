# -*- coding: utf-8 -*-
"""平板 step1（只读）：关掉遗留的主题选择器 → 读当前主题/页面 → 定位 MCP 卡。

输出：<OUT>/tablet_step1.txt
"""
import th


def main():
    th.log('=== 平板 step1 现场 ===')
    th.log('foreground = %s' % th.assert_fg('step1'))
    xml = th.pi.dump('t1')
    # 1) 若主题选择器开着（有「关闭」+ Scrim），关掉
    scrim = [n for n in th.nodes(xml) if 'Scrim' in (n.get('content-desc') or '')]
    close = th.find(xml, '关闭', clickable=True)
    if scrim or close:
        th.log('[1] 主题选择器开着：Scrim=%d 关闭按钮=%d ⇒ 关闭' % (len(scrim), len(close)))
        if close:
            th.tap(close[0], 1.5)
        else:
            th.pi.sh('input', 'keyevent', '4')  # 兜底：BACK（AGENTS 禁用系统返回键，此处仅在改状态前救场）
        xml = th.pi.dump('t1_closed')
    else:
        th.log('[1] 无遗留选择器')
    # 2) 当前页面可点节点
    th.log('[2] 当前屏可点节点：')
    th.dump_clickables(xml, limit=25)
    # 3) 当前主题行
    for n in th.nodes(xml):
        blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
        if 'App 主题' in blob:
            th.log('[3] 主题行: %s' % blob.replace('\n', ' | ')[:120])
    th.save('tablet_step1.txt')


if __name__ == '__main__':
    main()
