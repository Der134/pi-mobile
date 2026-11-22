"""OAuth 收尾：删除临时服务器 + 停 mock + 撤 adb reverse，并复核列表回空态。

不碰用户既有配置（本机 MCP 列表原本就是「未配置 MCP 服务器」）。
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oauth_setup as osu  # noqa: E402
import ph  # noqa: E402


def kill_mock():
    try:
        out = subprocess.run(['wmic', 'process', 'where', "name='node.exe'", 'get', 'ProcessId,CommandLine'],
                             capture_output=True, timeout=60).stdout.decode('utf-8', 'ignore')
    except (OSError, subprocess.SubprocessError):
        out = ''
    killed = []
    for line in out.splitlines():
        if 'mcp_http_server.mjs' in line:
            pid = line.strip().split()[-1]
            try:
                subprocess.run(['taskkill', '/F', '/PID', pid], capture_output=True, timeout=30)
                killed.append(pid)
            except (OSError, subprocess.SubprocessError):
                pass
    return killed


def main():
    ph.assert_foreground('oauth-cleanup')
    xml = osu.open_hub()
    card = None
    for n in ph.nodes(xml):
        if osu.NAME in (n.get('content-desc') or ''):
            card = n
            break
    if card is None:
        ph.log('[oauth] 临时服务器已不在列表（无需删除）')
    else:
        btn = [n for n in ph.nodes(xml) if '删除' in (n.get('content-desc') or '')
               and osu.NAME in (n.get('content-desc') or '')]
        if not btn:
            btn = [n for n in ph.nodes(xml) if '删除' in (n.get('content-desc') or '')]
        if btn:
            ph.tap(btn[0]['cx'], btn[0]['cy'], wait=1.5)
            confirm = [n for n in ph.nodes(ph.dump('oc_confirm'))
                       if (n.get('content-desc') or '').strip() == '删除']
            if confirm:
                ph.tap(confirm[0]['cx'], confirm[0]['cy'], wait=3.0)
                ph.log('[oauth] 已确认删除')
    xml2 = osu.open_hub()
    empty = '未配置 MCP 服务器' in xml2
    ph.log(f'[oauth] 列表回空态: {empty}')
    ph.sh('reverse', '--remove', 'tcp:8899')
    ph.log(f'[oauth] killed node mocks: {kill_mock()}')
    ph.log('[oauth] CLEANUP DONE')


if __name__ == '__main__':
    main()
