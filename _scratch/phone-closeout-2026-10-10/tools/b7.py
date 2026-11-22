"""B7 手机侧失败态复测（ISSUE-067 / ISSUE-070 / ISSUE-072）。

判据（零计费：黑洞代理 127.0.0.1:9 让请求立即失败，不产生真实调用）：
  ① 引擎页自检失败 → hero 显示「自检失败：…（原始错误：…）」；
  ② 竖→横→竖 三档，失败文案**不被** SP 里的旧成功回执（`上次自检 Ns ✓`）覆盖（ISSUE-070 手机侧）；
  ③ 手机聊天页的**当前回执面** = 团队面板「自检与安全探针」行（`_selfTestBarText`）——
     旧统计条自 ISSUE-090 起已改为会话统计条（自检回执不再显示在那里，见
     `chat_page.dart:1873` 唯一消费点）；本条验证面板行同样显示**失败**而非旧成功；
  ④ 横屏同口径复读（ISSUE-072 未实测项的当前等价面）。

口径：自检失败原因 = 黑洞代理（网络层），不涉及凭证/模型；真实 provider 失败样本另见批次 B/C。
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402
import sweep  # noqa: E402

NAV = {'引擎': (180, 2924), '聊天': (900, 2924), '设置': (1260, 2924)}
PROXY = 'http://127.0.0.1:9'      # pi 把它注入 HTTP_PROXY（http-dispatcher.js:38）⇒ 必须是合法 URL，否则 undici 构造失败会让引擎崩溃
OLD_SUCCESS = '上次自检 1.8s ✓'
L = []


def log(m):
    L.append(str(m))
    ph.log('[b7] ' + str(m))


def texts(xml):
    out = []
    for n in ph.nodes(xml):
        t = (n.get('content-desc') or '') + ' | ' + (n.get('text') or '')
        if t.strip(' |'):
            out.append(t.strip())
    return out


def find_text(xml, *keys):
    return [t for t in texts(xml) if all(k in t for k in keys)]


def hero_line(xml):
    """hero 副标题是一整行（前台 Service · 已自愈 N · 电池白名单 · [自检回执]）⇒ 精确匹配它。"""
    return [t for t in texts(xml) if '前台 Service' in t]


def restart_engine():
    sweep.reset_to_home()
    ph.tap(*NAV['引擎'], wait=2.0)
    xml = ph.dump('b7_engine_restart')
    btn = [n for n in ph.nodes(xml) if '强制重启' in (n.get('content-desc') or '')]
    if not btn:
        raise SystemExit('B7-FAIL: 强制重启未找到')
    ph.tap(btn[0]['cx'], btn[0]['cy'], wait=2.0)
    confirm = [n for n in ph.nodes(ph.dump('b7_restart_confirm'))
               if (n.get('content-desc') or '').strip() in ('重启', '确定', '强制重启')]
    if confirm:
        ph.tap(confirm[0]['cx'], confirm[0]['cy'], wait=2.0)
    for _ in range(20):
        time.sleep(2)
        xml = ph.dump('b7_engine_wait')
        if find_text(xml, '运行中'):
            break
    log('引擎已重启（让 httpProxy 生效）')


def set_proxy(value):
    """设置页 → 滚到 HTTP 代理行 → 改值 → 保存。value 为空串时只清空（恢复默认）。"""
    sweep.reset_to_home()
    ph.tap(*NAV['设置'], wait=2.0)
    for _ in range(3):
        ph.swipe(720, 1200, 720, 2600, ms=300, wait=0.6)
    row = None
    for i in range(14):
        xml = ph.dump(f'b7_proxy_{i:02d}')
        hits = [n for n in ph.nodes(xml) if 'HTTP 代理' in (n.get('content-desc') or '')]
        if hits:
            row = hits[0]
            break
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
    if row is None:
        raise SystemExit('B7-FAIL: HTTP 代理行未找到')
    log(f'代理行 box={row["box"]} dp={ph.dp(row["box"])} clk={row.get("clickable")}')
    ph.tap(row['cx'], row['cy'], wait=1.5)
    xml2 = ph.dump('b7_proxy_dlg')
    fields = [n for n in ph.nodes(xml2) if (n.get('class') or '').endswith('EditText')]
    if not fields:
        raise SystemExit('B7-FAIL: 代理输入框未找到')
    f = fields[0]
    ph.tap(f['cx'], f['cy'], wait=0.8)
    ph.sh('input', 'keyevent', 'KEYCODE_MOVE_END')
    for _ in range(30):
        ph.sh('input', 'keyevent', 'KEYCODE_DEL')
    if value:
        # `input text` 的空格必须写 %s；`.`/`:`/`/` 一律原样（AGENTS §5.3 ④）。
        ph.sh('input', 'text', value.replace(' ', '%s'))
    xml3 = ph.dump('b7_proxy_filled')
    ok = [n for n in ph.nodes(xml3) if (n.get('class') or '').endswith('EditText')]
    log(f'回读输入框 = {[n.get("text") for n in ok]}')
    save = [n for n in ph.nodes(xml3) if (n.get('content-desc') or '') in ('保存', '确定')]
    if not save:
        save = [n for n in ph.nodes(xml3) if '保存' in (n.get('content-desc') or '')]
    if not save:
        raise SystemExit('B7-FAIL: 保存按钮未找到')
    ph.tap(save[0]['cx'], save[0]['cy'], wait=2.0)


def run_selftest():
    sweep.reset_to_home()
    ph.tap(*NAV['引擎'], wait=2.0)
    xml = ph.dump('b7_engine')
    btn = [n for n in ph.nodes(xml) if '连通性自检' in (n.get('content-desc') or '')]
    if not btn:
        raise SystemExit('B7-FAIL: 连通性自检按钮未找到')
    ph.tap(btn[0]['cx'], btn[0]['cy'], wait=1.5)
    xml2 = ph.dump('b7_confirm')
    send = [n for n in ph.nodes(xml2) if (n.get('content-desc') or '').strip() in ('发送', '确定', '开始')]
    if send:
        ph.tap(send[0]['cx'], send[0]['cy'], wait=1.0)
    for _ in range(30):
        time.sleep(2)
        xml3 = ph.dump('b7_wait')
        h = hero_line(xml3)
        if h and ('自检失败' in h[0] or '上次自检' in h[0]):
            break
    return ph.dump('b7_result')


def team_receipt(tag, landscape=False):
    """聊天页 → 团队面板 → 「自检与安全探针」行。返回 (回执行文本, 面板dump)。"""
    sweep.reset_to_home(landscape=landscape)
    nav = sweep.LAND_NAV if landscape else NAV
    ph.tap(*nav['聊天'], wait=1.8)
    xml = ph.dump(tag + '_chat')
    hits = ph.find(xml, '团队', clickable=True)
    if not hits:
        return None, xml
    ph.tap(hits[0]['cx'], hits[0]['cy'], wait=1.6)
    x2 = ph.dump(tag + '_sheet')
    rows = [t for t in texts(x2) if '自检与安全探针' in t]
    ph.tap(720, 300, wait=1.0)      # 点遮罩关面板（不用系统 BACK）
    return (rows[0] if rows else None), x2


def statsbar(tag, landscape=False):
    sweep.reset_to_home(landscape=landscape)
    nav = sweep.LAND_NAV if landscape else NAV
    ph.tap(*nav['聊天'], wait=1.8)
    xml = ph.dump(tag + '_chat')
    return [t for t in texts(xml) if ('轮' in t and '步' in t) or 'tok' in t]


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('b7-start')

    pre, _ = team_receipt('b7_pre')
    log(f'前置：团队面板自检行 = {pre!r}（存在旧成功回执 = {OLD_SUCCESS in (pre or "")}）')

    set_proxy(PROXY)
    log(f'代理已设为 {PROXY}')
    restart_engine()

    xml = run_selftest()
    hero_p = hero_line(xml)
    log(f'竖屏 hero: {hero_p}')
    ph.shot('b7_01_portrait_fail', tag='b7')

    ph.rotate('landscape')
    xml_l = ph.dump('b7_landscape')
    log(f'横屏 hero: {hero_line(xml_l)}')
    ph.shot('b7_02_landscape_engine', tag='b7')
    bar_l = statsbar('b7_land', landscape=True)
    log(f'横屏聊天页统计条（会话统计，非回执）: {bar_l}')
    rec_l, _ = team_receipt('b7_land', landscape=True)
    log(f'横屏团队面板自检行: {rec_l!r}')
    ph.shot('b7_03_landscape_team', tag='b7')

    ph.rotate('portrait')
    bar_p = statsbar('b7_port')
    log(f'竖屏聊天页统计条: {bar_p}')
    rec_p, _ = team_receipt('b7_port')
    log(f'竖屏团队面板自检行: {rec_p!r}')

    sweep.reset_to_home()
    ph.tap(*NAV['引擎'], wait=2.0)
    xml_p = ph.dump('b7_engine_back')
    log(f'转回竖屏 hero（预期仍为失败文案）: {hero_line(xml_p)}')
    ph.shot('b7_05_portrait_engine_back', tag='b7')

    set_proxy('')
    log('代理已清空（移除 httpProxy 键 = 恢复默认）')
    restart_engine()
    ph.shot('b7_06_proxy_restored', tag='b7')
    rec_end, _ = team_receipt('b7_end')
    log(f'还原后团队面板自检行（终态）: {rec_end!r}')

    ok_fail = bool(hero_p) and any('自检失败' in t for t in hero_p)
    log(f'判据①（竖屏 hero 失败文案）= {ok_fail}')
    log(f'判据②（横屏 hero 仍失败）= {any("自检失败" in t for t in hero_line(xml_l))}')
    log(f'判据③（竖屏面板行非旧成功）= {rec_p is not None and "自检失败" in rec_p and OLD_SUCCESS not in rec_p}')
    log(f'判据④（横屏面板行非旧成功）= {rec_l is not None and "自检失败" in rec_l and OLD_SUCCESS not in rec_l}')

    out = os.path.join(ph.OUT, 'b7.txt')
    try:
        with open(out, 'w', encoding='utf-8') as f:
            f.write('\n'.join(L) + '\n')
    except OSError:
        pass


if __name__ == '__main__':
    main()
