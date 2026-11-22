"""标定（重跑）：设置页逐屏 dump 找 MCP 入口 → hub → 添加抽屉。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402

NAV_SETTINGS = (1260, 2924)


def main():
    ph.keep_awake(True)
    ph.rotate('portrait')
    ph.force_stop_launch()
    ph.assert_foreground('cal2')
    ph.tap(*NAV_SETTINGS, wait=2.2)
    ph.assert_foreground('settings')

    # 先回顶（向下滑 = 内容回到上方）
    for _ in range(3):
        ph.swipe(720, 1200, 720, 2600, ms=300, wait=0.6)

    hit = None
    for i in range(14):
        xml = ph.dump(f'cal2_set_{i:02d}')
        hits = ph.find(xml, 'MCP')
        if hits:
            hit = hits[0]
            ph.log(f'[cal2] 屏 {i} 命中 MCP: box={hit["box"]} dp={ph.dp(hit["box"])} '
                   f'desc={hit.get("content-desc")!r} clk={hit.get("clickable")}')
            break
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
    if hit is None:
        ph.log('[cal2] 14 屏未见 MCP')
        return

    ph.tap(hit['cx'], hit['cy'], wait=2.5)
    ph.assert_foreground('mcp-hub')
    xml = ph.dump('cal2_hub')
    img = ph.shot('cal2_hub', tag='cal')
    ph.log(f'[cal2] hub {img.size} nonwhite={ph.nonwhite(img)}')
    for nn in ph.clickables(xml):
        ph.log(f'[cal2] hub clk box={nn["box"]} dp={ph.dp(nn["box"])} '
               f'desc={(nn.get("content-desc") or "")[:60]!r}')


if __name__ == '__main__':
    main()
