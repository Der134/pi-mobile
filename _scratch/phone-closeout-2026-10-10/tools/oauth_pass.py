"""OAuth 弹窗视图抓取（22 套 × 1 视图）。

每套：切主题 → hub → （如已登录先「退出登录」）→ 点「登录 OAuth」→ 等对话框 → 截图 → 关掉。
说明：`pi mcp login --timeout 90` 由 App 固定传 90s；若 mock 的 /oauth/authorize 302 被设备浏览器走通，
流程会秒级完成（此时先 `退出登录` 以复原下一次的对话框形状）。
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oauth_setup as osu  # noqa: E402
import ph  # noqa: E402
import sweep  # noqa: E402


def ensure_app_front(tag):
    if ph.PKG not in ph.focused():
        ph.sh('am', 'start', '-n', ph.ACT)
        time.sleep(2.5)
    ph.assert_foreground(tag)


def find_server_card(xml):
    for n in ph.nodes(xml):
        d = n.get('content-desc') or ''
        if osu.NAME in d:
            return n
    return None


def tap_login(xml):
    """点卡片上的「登录 OAuth」按钮（按 desc 精确找）。"""
    hits = [n for n in ph.nodes(xml) if '登录 OAuth' in (n.get('content-desc') or '')]
    if not hits:
        return False
    ph.tap(hits[0]['cx'], hits[0]['cy'], wait=1.5)
    return True


def logout_if_needed(xml):
    card = [n for n in ph.nodes(xml) if osu.NAME in (n.get('content-desc') or '')]
    connected = bool(card) and any(k in card[0].get('content-desc', '') for k in ('已连接', '已授权', '已登录'))
    if not connected:
        return False                      # 未登录时卡片也显示「退出登录」按钮 ⇒ 只有真连上才退出
    hits = [n for n in ph.nodes(xml) if '退出登录' in (n.get('content-desc') or '')]
    if not hits:
        return False
    ph.tap(hits[0]['cx'], hits[0]['cy'], wait=1.5)
    ph.log('[oauth] 已点「退出登录」（复原下一次对话框形状）')
    return True


def wait_dialog(max_s=150):
    """等对话框出现；期间若前台被浏览器抢走则拉回 App。"""
    t0 = time.time()
    while time.time() - t0 < max_s:
        if ph.PKG not in ph.focused():
            ensure_app_front('oauth-poll')
        xml = ph.dump('oauth_poll')
        if ph.find(xml, 'MCP OAuth'):
            return time.time() - t0
        time.sleep(3)
    return None


def capture(num, st):
    d = os.path.join(sweep.SWEEP, f'{num:02d}')
    sweep.ensure_dir(d)
    osu.open_hub()
    xml = ph.dump('oauth_hub')
    if find_server_card(xml) is None:
        raise SystemExit('OAUTH-PASS-FAIL: 服务器卡未找到')
    logout_if_needed(xml)
    xml = ph.dump('oauth_hub2')
    if not tap_login(xml):
        raise SystemExit('OAUTH-PASS-FAIL: 登录 OAuth 按钮未找到')
    dt = wait_dialog()
    if dt is None:
        raise SystemExit('OAUTH-PASS-FAIL: 对话框未出现')
    img = ph.shot('phone_portrait_mcp_oauth', tag='sweep', subdir=f'{num:02d}')
    st['oauth'] = {'size': list(img.size), 'nonwhite': ph.nonwhite(img), 'wait_s': round(dt, 1)}
    ph.log(f'[oauth] {num:02d} 对话框 {dt:.1f}s 出现 nonwhite={st["oauth"]["nonwhite"]}')
    ph.tap(720, 260, wait=1.2)                    # 点遮罩关对话框
    xml = ph.dump('oauth_closed')
    st['oauth']['dialog_closed'] = not bool(ph.find(xml, 'MCP OAuth'))
    return st


def main():
    nums = [int(a) for a in sys.argv[1:] if not a.startswith('--')] or list(range(1, 23))
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ensure_app_front('oauth-pass')
    for num in nums:
        d = os.path.join(sweep.SWEEP, f'{num:02d}')
        st_path = os.path.join(d, 'status.json')
        st = sweep.read_json(st_path)
        if st.get('oauth'):
            ph.log(f'[oauth] {num:02d} 已有，跳过')
            continue
        if not st.get('theme_selected'):
            sweep.select_theme(num)
            name, delta, got = sweep.verify_theme(num)
            st['theme_selected'] = True
            st['verify'] = {'token': name, 'delta': delta, 'probes': [ph.hexs(g) for g in got]}
            sweep.write_json(st_path, st)
            ph.log(f'[oauth] {num:02d} 生效复核 {name} Δ{delta}')
        capture(num, st)
        sweep.write_json(st_path, st)
    ph.log('[oauth] ALL DONE')


if __name__ == '__main__':
    main()
