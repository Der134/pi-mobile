"""OAuth 视图重拍（22 套 × mcp_oauth）——修正首轮「未切主题」缺陷。

首轮 `oauth_pass.py` 因为 `status.json.theme_selected=True` 而**跳过选主题**，
17 张全部拍在当前主题（22 pipog）下 ⇒ 假证据。本脚本**强制**每套先选主题 + 令牌复核
（Δ≤10），再抓 OAuth 对话框；单套失败不中断，逐套记录。

用法：python oauth_pass2.py          # 全 22 套
      python oauth_pass2.py 1 2 ...  # 指定套（同样强制重拍）
"""
import os
import sys
import time
import traceback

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
        if osu.NAME in (n.get('content-desc') or ''):
            return n
    return None


def tap_login(xml):
    hits = [n for n in ph.nodes(xml) if '登录 OAuth' in (n.get('content-desc') or '')]
    if not hits:
        return False
    ph.tap(hits[0]['cx'], hits[0]['cy'], wait=1.5)
    return True


def wait_dialog(max_s=150):
    t0 = time.time()
    while time.time() - t0 < max_s:
        if ph.PKG not in ph.focused():
            ensure_app_front('oauth2-poll')
        xml = ph.dump('oauth2_poll')
        if ph.find(xml, 'MCP OAuth'):
            return time.time() - t0
        time.sleep(3)
    return None


def capture(num, tok, dt):
    d = os.path.join(sweep.SWEEP, f'{num:02d}')
    sweep.ensure_dir(d)
    osu.open_hub()
    xml = ph.dump('oauth2_hub')
    if find_server_card(xml) is None:      # 列表异步加载 ⇒ 等一次再读
        time.sleep(4)
        xml = ph.dump('oauth2_hub_retry')
    if find_server_card(xml) is None:
        raise RuntimeError('服务器卡未找到')
    if not tap_login(ph.dump('oauth2_hub2')):
        raise RuntimeError('登录 OAuth 按钮未找到')
    dt2 = wait_dialog()
    if dt2 is None:
        raise RuntimeError('对话框未出现')
    img = ph.shot('phone_portrait_mcp_oauth', tag='sweep', subdir=f'{num:02d}')
    ph.log(f'[oauth2] {num:02d} 对话框 {dt2:.1f}s 出现 nonwhite={ph.nonwhite(img)}')
    ph.tap(720, 260, wait=1.2)
    xml = ph.dump('oauth2_closed')
    return {'size': list(img.size), 'nonwhite': ph.nonwhite(img), 'wait_s': round(dt2, 1),
            'theme_token': tok[0], 'theme_delta': dt, 'dialog_closed': not bool(ph.find(xml, 'MCP OAuth'))}


def main():
    nums = [int(a) for a in sys.argv[1:] if not a.startswith('--')] or list(range(1, 23))
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ensure_app_front('oauth2-start')
    sweep.reset_to_home()

    fails = []
    for num in nums:
        st_path = os.path.join(sweep.SWEEP, f'{num:02d}', 'status.json')
        try:
            ph.assert_foreground(f'oauth2-{num}')
            sweep.reset_to_home()
            sweep.select_theme(num)
            tok = sweep.verify_theme(num)
            ph.log(f'[oauth2] {num:02d} 主题复核 {tok[0]} Δ{tok[1]} probes={[ph.hexs(g) for g in tok[2]]}')
            if tok[1] > 10:
                raise RuntimeError(f'主题复核 Δ{tok[1]} > 10（未生效）')
            st = sweep.read_json(st_path)
            st['num'] = num
            st['id'] = sweep.SPECS[num]['id']
            st['theme_selected'] = True
            st['verify'] = {'token': tok[0], 'delta': tok[1], 'probes': [ph.hexs(g) for g in tok[2]]}
            st['oauth'] = capture(num, tok, tok[1])
            sweep.write_json(st_path, st)
        except BaseException as e:  # noqa: BLE001 - 单套失败不中断全批
            fails.append((num, repr(e)))
            ph.log(f'[oauth2] {num:02d} FAIL: {e!r}')
            traceback.print_exc()
            try:
                ph.sh('am', 'start', '-n', ph.ACT)
                time.sleep(2.5)
            except Exception as e2:  # noqa: BLE001 - 恢复动作失败也要留痕，不吃掉
                ph.log(f'[oauth2] {num:02d} 恢复前台失败: {e2!r}')
    ph.log(f'[oauth2] DONE fails={fails}')


if __name__ == '__main__':
    main()
