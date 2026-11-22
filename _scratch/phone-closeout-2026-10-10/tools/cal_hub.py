"""标定：设置页 → MCP 协议生态（hub）→ 添加 Server（stdio）抽屉。

坐标全部现算；不改用户 MCP 配置（不保存）。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402

NAV_SETTINGS = (1260, 2924)


def open_hub():
    """从任意页回设置 → 滚到 MCP 卡 → 点开 hub。"""
    ph.tap(*NAV_SETTINGS, wait=2.0)
    for _ in range(3):
        ph.swipe(720, 1200, 720, 2600, ms=300, wait=0.6)
    for i in range(14):
        xml = ph.dump(f'calh_{i:02d}')
        hits = [n for n in ph.nodes(xml)
                if (n.get('content-desc') or '').startswith('MCP 服务器')]
        if hits:
            n = hits[0]
            ph.log(f'[calh] MCP 卡 屏{i} box={n["box"]} dp={ph.dp(n["box"])}')
            ph.tap(n['cx'], n['cy'], wait=2.5)
            return ph.dump('calh_hub')
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
    raise SystemExit('CALH-FAIL: MCP 卡未找到')


def main():
    ph.keep_awake(True)
    ph.assert_foreground('calh')
    xml = open_hub()
    ph.assert_foreground('hub')
    img = ph.shot('calh_hub', tag='cal')
    ph.log(f'[calh] hub {img.size} nonwhite={ph.nonwhite(img)}')
    for n in ph.clickables(xml):
        ph.log(f'[calh] hub clk box={n["box"]} dp={ph.dp(n["box"])} '
               f'desc={(n.get("content-desc") or "")[:60]!r}')

    # 添加 Server 入口
    add = ph.find(xml, '添加 Server')
    ph.log(f'[calh] 添加入口: {add[0]["box"] if add else "未找到"} '
           f'clk={add[0].get("clickable") if add else "-"}')
    if not add:
        return
    ph.tap(add[0]['cx'], add[0]['cy'], wait=1.5)
    xml2 = ph.dump('calh_menu')
    ph.log('[calh] 菜单：')
    for n in ph.nodes(xml2):
        d = n.get('content-desc') or ''
        if 'stdio' in d or 'HTTP' in d:
            ph.log(f'[calh]   box={n["box"]} clk={n.get("clickable")} desc={d[:40]!r}')
    items = [n for n in ph.nodes(xml2) if '添加 stdio' in (n.get('content-desc') or '')]
    if items:
        ph.tap(items[0]['cx'], items[0]['cy'], wait=1.8)
        xml3 = ph.dump('calh_drawer')
        img = ph.shot('calh_drawer', tag='cal')
        ph.log(f'[calh] drawer {img.size} nonwhite={ph.nonwhite(img)}')
        for n in ph.clickables(xml3):
            ph.log(f'[calh] drawer clk box={n["box"]} dp={ph.dp(n["box"])} '
                   f'desc={(n.get("content-desc") or "")[:60]!r}')
        # 关闭抽屉（点遮罩上方空白）
        ph.tap(720, 400, wait=1.5)
        xml4 = ph.dump('calh_after')
        ph.log(f'[calh] 抽屉关闭后 hub 标题在否: {bool(ph.find(xml4, "MCP 服务器管理"))}')


if __name__ == '__main__':
    main()
