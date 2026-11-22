"""OAuth 视图准备：host mock + adb reverse + 经 UI 添加临时 HTTP 服务器（用完即删）。

前置：`node _scratch/a12-http-2026-10-10/mcp_http_server.mjs`（/mcp-auth 恒 401 + 发现/DCR/授权 302 回环）。
纪律：不碰用户既有 MCP 配置语义（新增即删）；每步断言前台包名。
"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402

MOCK_DIR = os.path.join(ph.ROOT, r'_scratch\a12-http-2026-10-10')
MOCK_LOG = os.path.join(ph.OUT, 'oauth_mock.log')
NAME = 'probe-oauth-phone'
URL = 'http://127.0.0.1:8899/mcp-auth'
NAV_SETTINGS = (1260, 2924)


def sh_host(*args, **kw):
    return subprocess.run(args, capture_output=True, **kw)


def start_mock():
    env = dict(os.environ, MCP_HTTP_LOG=MOCK_LOG)
    srv = subprocess.Popen(['node', 'mcp_http_server.mjs'], cwd=MOCK_DIR, env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    ph.sh('reverse', 'tcp:8899', 'tcp:8899')
    ph.log(f'[oauth] mock pid={srv.pid} log={MOCK_LOG}')
    return srv.pid


def open_hub():
    ph.assert_foreground('oauth-openhub')      # 用户占用手机时会立刻 FAIL，而不是在别人 App 里乱滚
    ph.sh('am', 'start', '-n', ph.ACT)
    time.sleep(2.0)
    ph.tap(*NAV_SETTINGS, wait=2.0)
    for _ in range(3):
        ph.swipe(720, 1200, 720, 2600, ms=300, wait=0.6)
    for i in range(14):
        xml = ph.dump(f'os_hub_{i:02d}')
        hits = [n for n in ph.nodes(xml)
                if (n.get('content-desc') or '').startswith('MCP 服务器')]
        if hits:
            ph.tap(hits[0]['cx'], hits[0]['cy'], wait=2.2)
            ph.assert_foreground('oauth-hub')
            d = ph.dump('os_hub')
            if 'MCP 服务器管理' in d:
                return d
            # 卡片只露出下缘 22px 时点击偶尔不导航（间歇）⇒ 补滚一点让卡片完整露出，重点一次
            ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
            xml2 = ph.dump('os_hub_re')
            hits2 = [n for n in ph.nodes(xml2)
                     if (n.get('content-desc') or '').startswith('MCP 服务器')]
            if hits2:
                ph.tap(hits2[0]['cx'], hits2[0]['cy'], wait=2.2)
                ph.assert_foreground('oauth-hub2')
                return ph.dump('os_hub')
            continue
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
    raise SystemExit('OAUTH-SETUP-FAIL: MCP 卡未找到')


def add_server():
    xml = open_hub()
    if NAME in (xml or ''):
        ph.log(f'[oauth] 服务器 {NAME} 已存在，跳过新增')
        return
    add = ph.find(xml, '添加 Server', clickable=True)
    ph.tap(add[0]['cx'], add[0]['cy'], wait=1.2)
    xml2 = ph.dump('os_menu')
    items = [n for n in ph.nodes(xml2) if '添加 HTTP' in (n.get('content-desc') or '')]
    if not items:
        raise SystemExit('OAUTH-SETUP-FAIL: 添加 HTTP Server 菜单项未找到')
    ph.tap(items[0]['cx'], items[0]['cy'], wait=1.8)
    # 抽屉表单：标识 / URL 两个输入框
    fields = [n for n in ph.nodes(ph.dump('os_drawer'))
              if (n.get('class') or '').endswith('EditText')]
    fields = sorted(fields, key=lambda n: n['box'][1])
    ph.log(f'[oauth] 抽屉输入框 {len(fields)} 个: {[ph.dp(f["box"]) for f in fields]}')
    if len(fields) < 2:
        raise SystemExit('OAUTH-SETUP-FAIL: 抽屉输入框不足 2 个')
    ph.tap(fields[0]['cx'], fields[0]['cy'], wait=0.8)
    ph.sh('input', 'text', NAME)
    ph.tap(fields[1]['cx'], fields[1]['cy'], wait=0.8)
    ph.sh('input', 'text', URL)   # 空格才写 %s；`/` 与 `:` 一律原样（AGENTS §5.3 ④）
    img = ph.shot('os_filled', tag='oauth')
    ph.log(f'[oauth] 表单已填 nonwhite={ph.nonwhite(img)}')
    save = ph.find(ph.dump('os_filled_xml'), '保存')
    if not save:
        raise SystemExit('OAUTH-SETUP-FAIL: 保存按钮未找到')
    ph.tap(save[0]['cx'], save[0]['cy'], wait=3.0)
    time.sleep(6)                                  # 引擎重启
    ph.assert_foreground('oauth-saved')
    xml3 = open_hub()
    ok = NAME in xml3
    ph.log(f'[oauth] 保存后列表含 {NAME}: {ok}')
    return ok


def main():
    ph.keep_awake(True)
    ph.rotate('portrait')
    ph.assert_foreground('oauth-setup')
    start_mock()
    add_server()
    ph.log('[oauth] SETUP DONE')


if __name__ == '__main__':
    main()
