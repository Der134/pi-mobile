"""装机冒烟：v1.2.36 / 225 到手机 —— 四页可达 + 截图非白比 + 主题/版本核对。

零计费；不改用户数据。纪律：坐标一律 dump 现算；每阶段断言前台包名。
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402

TAG = 'smoke'
V = '1.2.36'


def nav(label):
    """底部导航：按 dump 现算中心点。"""
    xml = ph.dump('smoke_nav')
    hits = ph.find(xml, label, clickable=True, region=(0, 2700, 1440, 3168))
    if not hits:
        hits = ph.find(xml, label, region=(0, 2700, 1440, 3168))
    if not hits:
        raise SystemExit(f'NAV-FAIL: {label} not found')
    n = sorted(hits, key=lambda x: x['cy'])[0]
    ph.tap(n['cx'], n['cy'], wait=2.0)
    return n


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.force_stop_launch()
    ph.assert_foreground('launch')
    time.sleep(2)

    rows = []
    # 聊天页
    img = ph.shot('01_chat', tag=TAG)
    ph.log(f'[smoke] chat size={img.size} nonwhite={ph.nonwhite(img)}')
    rows.append(('chat', img.size, ph.nonwhite(img)))

    for label, name in (('引擎', '02_engine'), ('会话', '03_sessions'), ('设置', '04_settings')):
        n = nav(label)
        ph.assert_foreground('nav-' + label)
        img = ph.shot(name, tag=TAG)
        nw = ph.nonwhite(img)
        ph.log(f'[smoke] {label} box={n["box"]} dp={ph.dp(n["box"])} nonwhite={nw}')
        rows.append((label, img.size, nw))

    # 版本核对（设置页尾部）
    xml = ph.dump('smoke_settings')
    ver = ph.find(xml, V)
    ph.log(f'[smoke] settings 页含版本串 {V}: {bool(ver)}')

    # 会话数（数据保留）
    nav('会话')
    xml = ph.dump('smoke_sessions')
    cards = ph.find(xml, 'Part 1')
    ph.log(f'[smoke] sessions 页面节点（含 Part 1）= {len(cards)}')

    ph.log('')
    ph.log('| 页 | 截图尺寸 | 非白比 |')
    ph.log('|---|---|---|')
    for r in rows:
        ph.log(f'| {r[0]} | {r[1][0]}x{r[1][1]} | {r[2]} |')


if __name__ == '__main__':
    main()
