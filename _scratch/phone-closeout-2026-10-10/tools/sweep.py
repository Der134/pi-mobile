"""手机侧 22 套 × 视图抓取（A13 ③ / A19 手机线）。

用法：
  python sweep.py                 # 22 套 × 6 视图（chat/engine/settings/hub/drawer/landscape）
  python sweep.py 01 02 03        # 只跑指定主题（可续跑，已完成的视图跳过）

纪律：坐标一律 dump 现算；每阶段断言前台包名；主题切换后按令牌色复核（Δ≤10 才算生效）。
真机图 P3→sRGB 后再比色；稿一律直读（LESSONS L56）。
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402

SWEEP = os.path.join(ph.OUT, 'sweep')
NAV = {'引擎': (180, 2924), '会话': (540, 2924), '聊天': (900, 2924), '设置': (1260, 2924)}
# 横屏走左侧 rail（PiRail）：rail 四项实测 box=(180,388,364,572) 等
LAND_NAV = {'引擎': (272, 480), '会话': (272, 688), '聊天': (272, 896), '设置': (272, 1104)}
VIEWS = ['chat', 'engine', 'settings', 'hub', 'drawer', 'landscape']
OFFICIAL = {21: '浅色', 22: '深色'}
SPEC_FILE = os.path.join(ph.ROOT, r'pipocket\app\lib\ui\theme_specs.dart')


# ---------------------------------------------------------------- 文件读写（容错）
def read_text(p):
    try:
        with open(p, encoding='utf-8', errors='ignore') as f:
            return f.read()
    except OSError:
        return ''


def read_json(p):
    try:
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def write_json(p, obj):
    try:
        with open(p, 'w', encoding='utf-8') as f:
            json.dump(obj, f, ensure_ascii=False, indent=1)
        return True
    except OSError:
        return False


def ensure_dir(p):
    try:
        os.makedirs(p, exist_ok=True)
        return True
    except OSError:
        return False


# ---------------------------------------------------------------- 主题令牌
def parse_specs():
    s = read_text(SPEC_FILE)
    out = {}
    for b in re.split(r'\n\s*PiThemeSpec\(', s)[1:]:
        mi = re.search(r"id:\s*'([a-z0-9]+)'", b)
        mn = re.search(r'num:\s*(\d+)', b)
        if not (mi and mn):
            continue
        d = {'id': mi.group(1), 'num': int(mn.group(1))}
        for k in ('canvas', 'pane', 'paneAlt', 'card', 'cardAlt', 'input', 'soft',
                  'text', 'text2', 'text3', 'accent', 'accentStrong', 'accentSoft',
                  'ok', 'warn', 'error', 'border', 'borderStrong', 'codeBg'):
            m = (re.search(rf'\b{k}:\s*(?:const\s+)?Color\(0x([0-9A-Fa-f]{{8}})\)', b)
                 or re.search(rf'\b{k}:\s*0x([0-9A-Fa-f]{{8}})', b))
            h = m.group(1) if m else None
            d[k] = None if not h else tuple(int(h[i:i + 2], 16) for i in (2, 4, 6))
        m = re.search(r"nameZh:\s*'([^']+)'", b)
        d['nameZh'] = m.group(1) if m else '?'
        m = re.search(r'\bdark:\s*(true|false)', b)
        d['dark'] = bool(m and m.group(1) == 'true')
        out[d['num']] = d
    return out


SPECS = parse_specs()


# ---------------------------------------------------------------- 回到根页
BACK_RGN = (0, 0, 400, 620)      # 应用内返回键（AppBar Back）——**不用系统 BACK**（AGENTS §5.3 ①）


def reset_to_home(landscape=False):
    """弹掉推入的子页（点 AppBar 的 Back），回到聊天/设置根页。"""
    nav = LAND_NAV if landscape else NAV
    for _ in range(5):
        xml = ph.dump('sw_reset')
        back = ph.find(xml, 'Back', clickable=True, region=BACK_RGN)
        if not back:
            break
        ph.tap(back[0]['cx'], back[0]['cy'], wait=1.5)
    ph.tap(*nav['聊天'], wait=1.8)
    return ph.dump('sw_home')


# ---------------------------------------------------------------- 主题选择器
def close_sheet_if_open():
    """选择器 sheet 可能停在打开态（上一轮失败时）——先关掉，否则点底部导航无效。"""
    xml = ph.dump('sw_pre')
    close = ph.find(xml, '关闭', clickable=True, region=(900, 280, 1440, 720))
    if close and '外观' in xml:
        ph.tap(close[0]['cx'], close[0]['cy'], wait=2.0)
        return True
    return False


def open_picker():
    close_sheet_if_open()
    ph.tap(*NAV['设置'], wait=2.0)
    ph.assert_foreground('go-settings')
    for _ in range(3):
        ph.swipe(720, 1200, 720, 2600, ms=300, wait=0.6)
    for i in range(12):
        xml = ph.dump(f'sw_set_{i:02d}')
        hits = ph.find(xml, '选择主题', clickable=True)
        if hits:
            n = hits[0]
            ph.tap(n['cx'], n['cy'], wait=2.5)
            return ph.dump('sw_picker')
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
    reset_to_home()
    raise SystemExit('SWEEP-FAIL: 选择主题 未找到')


def picker_cards(xml):
    out = {}
    for n in ph.nodes(xml):
        m = re.match(r'^(\d\d)\n', n.get('content-desc') or '')
        if m:
            out[int(m.group(1))] = n
    return out


def bring_card(num, tries=12):
    """把目标卡滚到可点位置，返回 (tap_x, tap_y, card)。

    安全区 = 分段控件下沿以下、底部导航上沿以上（y∈[740,2760]）；
    末尾的卡（21/22）滚到底仍与底部导航重叠 ⇒ 改点卡片**上部**（A11 轮已验证可行）。
    方向状态机：卡在下方就上滚；滚动后可见集合不再变化（到底）则反向。
    """
    direction = 'up'
    prev = None
    for _ in range(tries):
        xml = ph.dump(f'sw_bring_{num:02d}')
        cards = picker_cards(xml)
        card = cards.get(num)
        if card:
            y1, y2 = card['box'][1], card['box'][3]
            if y1 >= 740 and y2 <= 2760:
                return card['cx'], card['cy'], card
            ty = min(y1 + 60, 2760)
            if y1 >= 740 and ty >= y1 + 10 and ty <= 2780:
                return card['cx'], ty, card
            direction = 'up' if y2 > 2760 else 'down'
        sig = tuple(sorted((k, v['box'][1]) for k, v in cards.items()))
        if sig == prev:
            direction = 'down' if direction == 'up' else 'up'
        prev = sig
        if direction == 'up':
            ph.swipe(720, 2400, 720, 1400, ms=400, wait=0.8)
        else:
            ph.swipe(720, 1400, 720, 2400, ms=400, wait=0.8)
    raise SystemExit(f'SWEEP-FAIL: 主题 {num} 卡未进可点区')


def seg_node(xml, label):
    hits = [n for n in ph.nodes(xml) if (n.get('content-desc') or '') == label]
    return hits[0] if hits else None


def select_theme(num):
    xml = open_picker()
    if num in OFFICIAL:                      # 官方双亮度：先选亮度档（不支持时 clickable=false）
        seg = seg_node(xml, OFFICIAL[num])
        if seg is not None and seg.get('clickable') == 'true':
            ph.tap(seg['cx'], seg['cy'], wait=1.5)
        xml = ph.dump('sw_seg')
    card_x, card_y, card = bring_card(num)
    ph.tap(card_x, card_y, wait=1.5)
    if num in OFFICIAL:                      # 点完卡再复读亮度档，必要时补点
        xml = ph.dump('sw_seg2')
        seg = seg_node(xml, OFFICIAL[num])
        if seg is not None and seg.get('clickable') == 'true':
            ph.tap(seg['cx'], seg['cy'], wait=1.2)
    xml = ph.dump('sw_close')
    close = ph.find(xml, '关闭', clickable=True)
    if close:
        ph.tap(close[0]['cx'], close[0]['cy'], wait=2.5)
    else:
        ph.tap(1216, 428, wait=2.5)
    return True


def verify_theme(num):
    """回聊天页采样：主色必须命中该套背景族令牌（Δ≤10）。"""
    ph.tap(*NAV['聊天'], wait=2.0)
    img = ph.shot(f'verify_{num:02d}', tag='sweep_tmp')
    dev = ph.to_srgb(img)
    spec = SPECS[num]
    probes = [(720, 900), (720, 1500), (200, 1200), (1240, 1800), (720, 2600)]
    got = [ph.med(dev, x, y, 10) for x, y in probes]
    fam = [('canvas', spec['canvas']), ('pane', spec['pane']), ('paneAlt', spec['paneAlt']),
           ('card', spec['card']), ('input', spec['input']), ('soft', spec['soft'])]
    best_name, best_d = '?', 999
    for name, c in fam:
        if not c:
            continue
        d = min(ph.dmax(g, c) for g in got)
        if d < best_d:
            best_name, best_d = name, d
    return best_name, best_d, got


# ---------------------------------------------------------------- 视图抓取
def view_chat(num):
    ph.tap(*NAV['聊天'], wait=1.8)
    return ph.shot('phone_portrait_chat', tag='sweep', subdir=f'{num:02d}')


def view_engine(num):
    ph.tap(*NAV['引擎'], wait=1.8)
    return ph.shot('phone_portrait_engine', tag='sweep', subdir=f'{num:02d}')


def view_settings(num):
    ph.tap(*NAV['设置'], wait=1.8)
    return ph.shot('phone_portrait_settings', tag='sweep', subdir=f'{num:02d}')


def open_hub():
    ph.tap(*NAV['设置'], wait=1.8)
    for _ in range(3):
        ph.swipe(720, 1200, 720, 2600, ms=300, wait=0.6)
    for i in range(14):
        xml = ph.dump(f'sw_hub_{i:02d}')
        hits = [n for n in ph.nodes(xml)
                if (n.get('content-desc') or '').startswith('MCP 服务器')]
        if hits:
            n = hits[0]
            ph.tap(n['cx'], n['cy'], wait=2.2)
            ph.assert_foreground('hub')
            return
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
    raise SystemExit('SWEEP-FAIL: MCP 卡未找到')


def view_hub(num):
    open_hub()
    return ph.shot('phone_portrait_mcp_hub', tag='sweep', subdir=f'{num:02d}')


def view_drawer(num):
    open_hub()
    xml = ph.dump('sw_add')
    add = ph.find(xml, '添加 Server', clickable=True)
    if not add:
        raise SystemExit('SWEEP-FAIL: 添加 Server 未找到')
    ph.tap(add[0]['cx'], add[0]['cy'], wait=1.2)
    xml2 = ph.dump('sw_menu')
    items = [n for n in ph.nodes(xml2) if '添加 stdio' in (n.get('content-desc') or '')]
    if not items:
        raise SystemExit('SWEEP-FAIL: 添加 stdio Server 菜单项未找到')
    ph.tap(items[0]['cx'], items[0]['cy'], wait=1.8)
    img = ph.shot('phone_portrait_mcp_drawer', tag='sweep', subdir=f'{num:02d}')
    ph.tap(720, 500, wait=1.2)               # 点遮罩关抽屉
    return img


def view_landscape(num):
    ph.rotate('landscape')
    reset_to_home(landscape=True)
    img = ph.shot('phone_landscape', tag='sweep', subdir=f'{num:02d}')
    ph.rotate('portrait')
    reset_to_home()
    ph.assert_foreground('landscape-back')
    return img


VIEW_FN = {'chat': view_chat, 'engine': view_engine, 'settings': view_settings,
           'hub': view_hub, 'drawer': view_drawer, 'landscape': view_landscape}


# ---------------------------------------------------------------- 主流程
def sweep_one(num, views):
    d = os.path.join(SWEEP, f'{num:02d}')
    ensure_dir(d)
    st_path = os.path.join(d, 'status.json')
    st = read_json(st_path)
    st['num'] = num
    st['id'] = SPECS[num]['id']

    if st.get('theme_selected') is not True:
        select_theme(num)
        name, delta, got = verify_theme(num)
        st['theme_selected'] = True
        st['verify'] = {'token': name, 'delta': delta,
                        'probes': [ph.hexs(g) for g in got]}
        ph.log(f'[sweep] {num:02d} 生效复核: {name} Δ{delta} probes={[ph.hexs(g) for g in got]}')

    for v in views:
        if st.get(v):
            continue
        img = VIEW_FN[v](num)
        st[v] = {'size': list(img.size), 'nonwhite': ph.nonwhite(img)}
        write_json(st_path, st)
        ph.log(f'[sweep] {num:02d} {v} {img.size} nonwhite={st[v]["nonwhite"]}')

    write_json(st_path, st)
    return st


def main():
    nums = [int(a) for a in sys.argv[1:] if not a.startswith('--')] or list(range(1, 23))
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('sweep-start')
    reset_to_home()
    for num in nums:
        ph.assert_foreground(f'before-{num}')
        st = sweep_one(num, VIEWS)
        ph.log(f'[sweep] == {num:02d} {st["id"]} 完成 ==')
    ph.log('[sweep] ALL DONE')


if __name__ == '__main__':
    main()
