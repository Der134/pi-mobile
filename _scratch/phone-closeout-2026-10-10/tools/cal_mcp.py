"""标定：设置页 → MCP 协议生态（hub）→ 添加 Server 抽屉；并记录坐标。

纪律：坐标一律 dump 现算。零计费（不触发登录）。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402

NAV_SETTINGS = (1260, 2924)


def go_settings():
    ph.tap(*NAV_SETTINGS, wait=2.0)
    ph.assert_foreground('settings')


def scroll_find(keys, tries=12, dy=1400):
    xml = ''
    for i in range(tries):
        xml = ph.dump(f'calmcp_{keys[0]}_{i}')
        hits = ph.find(xml, *keys, clickable=True)
        if hits:
            return hits[0], xml
        ph.swipe(720, 2400, 720, 2400 - dy, ms=400, wait=0.8)
    return None, xml


def main():
    ph.keep_awake(True)
    ph.rotate('portrait')
    ph.assert_foreground('calmcp')

    # 若在选择器里先关掉
    xml = ph.dump('calmcp_state0')
    close = ph.find(xml, '关闭', clickable=True)
    if close:
        ph.tap(close[0]['cx'], close[0]['cy'], wait=2.0)

    go_settings()
    n, xml = scroll_find(['MCP'])
    ph.log(f'[calmcp] MCP 入口: {n["box"] if n else "未找到"} desc={((n or {}).get("content-desc") or "")[:80]!r}')
    if n:
        ph.tap(n['cx'], n['cy'], wait=2.5)
    ph.assert_foreground('mcp-hub')
    xml = ph.dump('calmcp_hub')
    img = ph.shot('cal_hub', tag='cal')
    ph.log(f'[calmcp] hub 截图 {img.size} nonwhite={ph.nonwhite(img)}')
    for nn in ph.clickables(xml):
        d = (nn.get('content-desc') or '')[:70]
        ph.log(f'[calmcp] hub clickable box={nn["box"]} dp={ph.dp(nn["box"])} desc={d!r}')

    # 打开添加抽屉
    hits = ph.find(xml, '添加', clickable=True)
    ph.log(f'[calmcp] 添加入口 {hits[0]["box"] if hits else "未找到"}')
    if hits:
        ph.tap(hits[0]['cx'], hits[0]['cy'], wait=1.5)
        xml2 = ph.dump('calmcp_addmenu')
        for nn in ph.clickables(xml2):
            ph.log(f'[calmcp] menu clickable box={nn["box"]} desc={(nn.get("content-desc") or "")[:50]!r}')
        items = ph.find(xml2, 'stdio', clickable=True)
        if items:
            ph.tap(items[0]['cx'], items[0]['cy'], wait=1.8)
            xml3 = ph.dump('calmcp_drawer')
            img = ph.shot('cal_drawer', tag='cal')
            ph.log(f'[calmcp] drawer 截图 {img.size} nonwhite={ph.nonwhite(img)}')
            for nn in ph.clickables(xml3):
                ph.log(f'[calmcp] drawer clickable box={nn["box"]} desc={(nn.get("content-desc") or "")[:50]!r}')
            # 关闭抽屉：点标题外
            ph.tap(720, 300, wait=1.5)
            xml4 = ph.dump('calmcp_afterclose')
            ph.log(f'[calmcp] 关闭后 hub 是否还在: {bool(ph.find(xml4, "MCP 服务器管理"))}')


if __name__ == '__main__':
    main()
