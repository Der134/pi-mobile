# -*- coding: utf-8 -*-
"""手机端主题选择 + 顶部遥测条几何复核。

用法：python p_pick.py <NN> [tag]
输出：<OUT>/pick_<NN>.txt + shots/pick_<NN>_*.png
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
LABELS = ('RPC 延迟', 'APP 内存', 'MCP 节点', 'MCP 生态')
LOG = []


def log(m):
    LOG.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def tap_nav(label):
    xml = ph.dump('pk_nav_%s' % label)
    for n in ph.nodes(xml):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip() == label:
            ph.tap(n['cx'], n['cy'], 2.0)
            return True
    return False


def find_click(xml, key):
    for n in ph.nodes(xml):
        if n.get('clickable') != 'true':
            continue
        blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
        if key in blob:
            return n
    return None


def open_sheet():
    xml = ph.dump('pk_set0')
    for i in range(20):
        btn = find_click(xml, '选择主题')
        if btn:
            log('[sheet] 选择主题按钮 box=%s' % (btn['box'],))
            ph.tap(btn['cx'], btn['cy'], 2.2)
            return ph.dump('pk_sheet')
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
        xml = ph.dump('pk_set%d' % (i + 1))
    return None


def close_sheet():
    d = ph.dump('pk_close')
    btn = find_click(d, '关闭')
    if btn:
        ph.tap(btn['cx'], btn['cy'], 1.6)
        return True
    return False


def to_top():
    for _ in range(8):
        ph.swipe(720, 700, 720, 2700, ms=350, wait=0.6)
    time.sleep(1.0)


def measure(tag):
    xml = ph.dump('pk_%s_top' % tag)
    found = []
    theme = ''
    for n in ph.nodes(xml):
        d = n.get('content-desc') or ''
        if 'App 主题' in d:
            theme = d.split('当前：')[-1].split('）')[0].split(')')[0] if '当前：' in d else d[:40]
        for k in LABELS:
            if d == k or (k in d and len(d) < 24):
                found.append((k, n['box']))
    for k, box in found:
        log('  %-6s box=%s' % (k, box))
    if len(found) >= 3:
        ys = [b[1] for _, b in found[:3]]
        xs = [b[0] for _, b in found[:3]]
        log('  top-y 极差 = %d ⇒ %s；left-x = %s' % (max(ys) - min(ys), '横排' if max(ys) - min(ys) < 40 else '竖排', xs))
    else:
        log('  只找到 %d 个模块标签' % len(found))
    log('  当前主题 = %s' % theme)
    img = ph.shot('pick_%s_top' % tag)
    log('  shot=pick_%s_top nonwhite=%.4f' % (tag, ph.nonwhite(img)))


def pick(num):
    sheet = open_sheet()
    if sheet is None:
        log('FAIL: 未打开主题选择器')
        return False
    key = '%02d' % num
    card = None
    for n in ph.nodes(sheet):
        if n.get('clickable') == 'true' and (n.get('content-desc') or '').lstrip().startswith(key):
            card = n
            break
    if card is None:
        log('FAIL: 选择器里找不到 %s 卡（可能需滚动）' % key)
        img = ph.shot('pk_sheet_nofind')
        log('  shot=pk_sheet_nofind nonwhite=%.4f' % ph.nonwhite(img))
        return False
    log('[pick] %s 卡 box=%s desc=%r' % (key, card['box'], (card.get('content-desc') or '')[:60]))
    ph.tap(card['cx'], card['cy'], 1.8)
    if num in (21, 22):
        # 官方双变体：显式钉亮度（21 浅色 / 22 深色）
        d = ph.dump('pk_bright')
        want = '深色' if num == 22 else '浅色'
        b = find_click(d, want)
        if b:
            ph.tap(b['cx'], b['cy'], 1.4)
        else:
            log('  [warn] 未找到亮度分段「%s」' % want)
    close_sheet()
    time.sleep(1.8)
    d = ph.dump('pk_after')
    for n in ph.nodes(d):
        blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
        if 'App 主题' in blob:
            log('[pick] 切换后主题行 = %r' % blob.replace('\n', ' | ')[:90])
            break
    return True


def main():
    num = int(sys.argv[1])
    tag = sys.argv[2] if len(sys.argv) > 2 else ('%02d' % num)
    log('=== 手机主题 %02d 复核 %s ===' % (num, time.strftime('%Y-%m-%d %H:%M:%S')))
    log('foreground = %s' % ph.assert_foreground('pick'))
    ph.keep_awake(True)
    tap_nav('设置')
    if not pick(num):
        log('FAIL: 选择主题失败')
    else:
        to_top()
        measure(tag)
    with io.open(os.path.join(OUT, 'pick_%s.txt' % tag), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    log('=== 结束 ===')


if __name__ == '__main__':
    main()
