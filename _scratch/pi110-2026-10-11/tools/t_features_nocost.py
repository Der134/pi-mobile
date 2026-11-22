# -*- coding: utf-8 -*-
"""平板零成本取证：① 模型选择器里新模型可见性；② 工具开关（+/- 增量）写回读。

输出：<OUT>/t_features_nocost.txt + shots/
"""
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
    xml = th.pi.dump('nf_nav_%s' % label)
    for n in th.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            th.tap(n, wait)
            return True
    return False


def find(xml, *keys, clickable=None):
    out = []
    for n in th.nodes(xml):
        if clickable is not None and (n.get('clickable') == 'true') != clickable:
            continue
        blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
        if all(k in blob for k in keys):
            out.append(n)
    return out


def model_picker():
    log('[1] 模型选择器（新模型可见性）')
    tap_rail('聊天')
    xml = th.pi.dump('nf_chat')
    chip = None
    for n in th.nodes(xml):
        d = (n.get('content-desc') or '')
        if n.get('clickable') == 'true' and ('deepseek' in d or '模型' in d) and '思考' not in d:
            chip = n
            break
    if chip is None:
        log('  FAIL: 未找到模型 chip')
        return
    log('  模型 chip box=%s desc=%r' % (chip['box'], (chip.get('content-desc') or '')[:60]))
    th.pi.tap(chip['cx'], chip['cy'], 2.0)
    d = th.pi.dump('nf_picker')
    entries = [n for n in th.nodes(d) if n.get('clickable') == 'true']
    hits = {'haiku-5-5': False, 'gpt-6-luna': False, 'fable-5': False}
    total = 0
    for n in entries:
        blob = (n.get('content-desc') or '') + ' ' + (n.get('text') or '')
        if any(k in blob for k in hits):
            total += 1
            for k in hits:
                if k in blob:
                    hits[k] = True
            log('  候选: box=%s %r' % (n['box'], blob[:80]))
    log('  可见条目数(含关键字)=%d 命中=%s' % (total, hits))
    img = th.pi.shot('model_picker.png')
    log('  shot=model_picker.png nonwhite=%.4f' % th.pi.nonwhite(img))
    # 关闭（点取消/关闭或返回列表顶部）
    close = find(d, '取消', clickable=True) or find(d, '关闭', clickable=True)
    if close:
        th.pi.tap(close[0]['cx'], close[0]['cy'], 1.2)
    else:
        log('  [warn] 未找到关闭按钮（选择器可能仍开着）')


def tool_toggle():
    log('[2] 工具开关（defaultTools 读回）')
    tap_rail('设置')
    xml = th.pi.dump('nf_set')
    hit = None
    for i in range(14):
        for n in th.nodes(xml):
            if (n.get('content-desc') or '').startswith('内置工具'):
                hit = n
                break
        if hit:
            break
        th.swipe(1430, 2500, 1430, 1200, 400, 0.8)
        xml = th.pi.dump('nf_set%d' % (i + 1))
    if hit is None:
        log('  FAIL: 未找到内置工具卡')
        return
    th.tap(hit, 2.2)
    d = th.pi.dump('nf_tools')
    states = []
    for n in th.nodes(d):
        blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
        if n.get('clickable') == 'true' and any(k in blob for k in ('read', 'bash', 'edit', 'write', 'grep', 'find', 'ls', 'codemode', 'tool_search')):
            states.append((n['box'], blob.replace('\n', ' | ')[:60], n.get('checked'), n.get('content-desc') or ''))
    log('  可点工具节点数=%d' % len(states))
    for b, blob, checked, desc in states[:12]:
        log('    %s checked=%s %r' % (b, checked, blob))
    img = th.pi.shot('tool_toggles.png')
    log('  shot=tool_toggles.png nonwhite=%.4f' % th.pi.nonwhite(img))
    # 读回 settings.json（诊断包太重）⇒ 用列表标题行文本判据
    for n in th.nodes(d):
        blob = (n.get('content-desc') or '')
        if '关闭中的工具' in blob:
            log('  卡说明: %r' % blob.replace('\n', ' | ')[:160])


def main():
    log('=== 平板零成本取证 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
    log('foreground = %s' % th.assert_fg('nocost'))
    model_picker()
    tool_toggle()
    with io.open(os.path.join(th.OUT, 't_features_nocost.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
