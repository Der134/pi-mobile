"""标定：手机主题选择器（22 卡网格 + 亮度分段）+ 设置页入口。

输出到 REPORT.txt 供后续脚本复用。纪律：坐标一律 dump 现算。
"""
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402

# 已标定（上一轮 ROUND5，2026-10-09）：底部导航 x 180/540/900/1260 y≈2924；
# 设置页「选择主题」行 bounds (886,2045)-(1328,2237)。
NAV_SETTINGS = (1260, 2924)


def go_settings():
    ph.tap(*NAV_SETTINGS, wait=2.0)
    ph.assert_foreground('settings')


def open_picker():
    """滚到「选择主题」行并点开；返回选择器 dump。"""
    for i in range(10):
        xml = ph.dump(f'cal_set_{i}')
        hits = ph.find(xml, '选择主题', clickable=True)
        if hits:
            n = hits[0]
            ph.log(f'[cal] 选择主题 row box={n["box"]} dp={ph.dp(n["box"])}')
            ph.tap(n['cx'], n['cy'], wait=2.5)
            return ph.dump('cal_picker')
        ph.swipe(720, 2400, 720, 1000, ms=400, wait=0.8)
    raise SystemExit('CAL-FAIL: 选择主题 not found')


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('cal-start')

    go_settings()
    xml = open_picker()
    ph.assert_foreground('picker')

    cards = []
    for n in ph.nodes(xml):
        d = n.get('content-desc') or ''
        m = re.match(r'^(\d\d)\n', d)
        if m:
            cards.append((m.group(1), n))
    ph.log(f'[cal] picker 卡数 = {len(cards)}')
    rows = {}
    for num, n in cards:
        rows.setdefault(n['box'][1], []).append((num, n['box'], n.get('clickable')))
    for y in sorted(rows):
        items = sorted(rows[y], key=lambda z: z[1][0])
        ph.log(f'[cal] row y={y} dp={round(y / ph.SCALE, 1)}: ' +
               ' | '.join(f'{num} box={b} clk={c}' for num, b, c in items))

    # 亮度分段
    for label in ('浅色', '深色', '跟随系统'):
        hits = ph.find(xml, label)
        ph.log(f'[cal] 亮度「{label}」: ' +
               (' | '.join(f'box={h["box"]} clk={h.get("clickable")} sel={h.get("selected")}'
                           for h in hits) or '未找到'))

    # 关闭按钮
    hits = ph.find(xml, '关闭', clickable=True)
    ph.log(f'[cal] 关闭: {hits[0]["box"] if hits else "未找到"}')

    img = ph.shot('cal_picker', tag='cal')
    ph.log(f'[cal] picker 截图 {img.size} nonwhite={ph.nonwhite(img)}')
    time.sleep(0.2)
    ph.shot('cal_picker_full', tag='cal')


if __name__ == '__main__':
    main()
