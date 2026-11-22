# ruff: noqa
"""PW6：A12/B11 残余 —— App UI「登录 OAuth」真机验证（host 侧 mock + adb reverse，零成本）。

前置：host `node mcp_http_server.mjs`（a12-http 探针：/mcp-auth 恒 401 + resource_metadata + RFC 9728/8414 + DCR + PKCE 授权 URL）。
判据：① HTTP 服务器经 UI 添加成功；② 点「登录 OAuth」后 `pi mcp login` 走完发现/DCR 并打印
      `…/oauth/authorize?…code_challenge=…S256…`；③ App 对话框显示该 URL（复制链接可用）；
④ 删除还原。
"""
import io
import os
import subprocess
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools')
import tp  # pyright: ignore[reportMissingImports]
import pi  # pyright: ignore[reportMissingImports]

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
SER = '02888C1205441540'
HTTPDIR = r'F:\workspace\pi-mobile\_scratch\a12-http-2026-10-10'
LOG = os.path.join(HTTPDIR, 'pw6_oauth.log')
OUT = r'F:\workspace\pi-mobile\_scratch\a12-stdio-oauth-2026-10-10\pw6_oauth.txt'
NAME = 'probe-oauth'
URL = 'http://127.0.0.1:8899/mcp-auth'
L = []


def log(m):
    L.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def texts(tag='pw6'):
    return [((nd.get('content-desc') or '') + ' | ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            for nd in pi.nodes(pi.dump(tag))]


def find(pred, tag='pw6f'):
    for nd in pi.clickables(pi.dump(tag)):
        b = ((nd.get('content-desc') or '') + ' | ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        if pred(nd, b):
            return nd, b
    return None, None


def edits(tag='pw6e'):
    out = []
    for nd in pi.nodes(pi.dump(tag)):
        if nd.get('class', '').endswith('EditText'):
            out.append(nd)
    return sorted(out, key=lambda n: n['box'][1])


log('=== PW6 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
# ① 启动 mock + adb reverse
env = dict(os.environ, MCP_HTTP_LOG=LOG)
srv = subprocess.Popen(['node', 'mcp_http_server.mjs'], cwd=HTTPDIR, env=env,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.5)
subprocess.run([ADB, '-s', SER, 'reverse', 'tcp:8899', 'tcp:8899'], capture_output=True, timeout=30)
log('mock started pid=%s；adb reverse up' % srv.pid)

try:
    pi.awake_foreground()
    if pi.shot_size() != (3200, 2136):
        pi.rotate('landscape')
        time.sleep(1.2)

    # ② 已在 MCP 服务器管理页（上一批收尾停在此页）；添加 HTTP 服务器
    add, b = find(lambda nd, b: '添加 Server' in b)
    if add is None:
        log('!! 不在 MCP 管理页（%s）' % [x[:40] for x in texts() if x][:6])
        raise SystemExit(1)
    pi.tap(add['cx'], add['cy'], 1.5)
    http, b = find(lambda nd, b: '添加 HTTP Server' in b)
    log('菜单项 = %r' % (b[:40] if b else None))
    if http is None:
        log('!! 未找到「添加 HTTP Server」')
        raise SystemExit(1)
    pi.tap(http['cx'], http['cy'], 1.8)
    for value, idx, label in [(NAME, 0, '标识'), (URL, 1, 'URL')]:
        es = edits()
        log('%s 字段数=%d' % (label, len(es)))
        pi.tap(es[idx]['cx'], es[idx]['cy'], 1.0)
        pi.sh('input', 'text', value.replace(':', '%3A').replace('/', '%2F') if False else value)
        time.sleep(0.5)
        log('  %s = %r' % (label, (edits()[idx].get('text') or '')))
    save, b = find(lambda nd, b: '保存并重启引擎生效' in b)
    if save is None:
        log('!! 未找到保存按钮')
        raise SystemExit(1)
    pi.tap(save['cx'], save['cy'], 2.0)
    time.sleep(3.0)
    log('保存回执: %s' % [x[:80] for x in texts('pw6_save') if '保存' in x][:2])

    # ③ 等引擎重启后列表出现（连接失败属预期：/mcp-auth 恒 401）
    time.sleep(16.0)
    ts = []
    for i in range(5):
        ts = texts('pw6_l%d' % i)
        if any(NAME in x for x in ts):
            break
        time.sleep(4.0)
    log('列表: %s' % [x[:110] for x in ts if NAME in x][:2])
    tp.shot('pw6_00_added')

    # ④ 点「登录 OAuth」→ 等 pi 走完发现/DCR（--timeout 90，App 侧 120s）
    btn, b = find(lambda nd, b: '登录 OAuth' in b)
    log('登录入口 = %r' % (b[:30] if b else None))
    if btn is None:
        log('!! 未找到「登录 OAuth」')
        raise SystemExit(1)
    pi.tap(btn['cx'], btn['cy'], 2.0)
    t0 = time.time()
    hit = None
    while time.time() - t0 < 135:
        ts = texts('pw6_wait')
        blob = '\n'.join(ts)
        if 'oauth/authorize' in blob or '复制链接' in blob or 'code_challenge' in blob:
            hit = [x for x in ts if 'oauth/authorize' in x or 'code_challenge' in x or '复制链接' in x][:4]
            break
        time.sleep(6.0)
    log('t=%.0fs 登录对话框命中: %s' % (time.time() - t0, [h[:160] for h in (hit or [])]))
    tp.shot('pw6_01_oauth_dialog')
    # 复制链接按钮
    cp, b = find(lambda nd, b: '复制链接' in b)
    if cp:
        pi.tap(cp['cx'], cp['cy'], 1.0)
        log('已点「复制链接」')
    # 关闭对话框（点 Dismiss / 取消）
    dis, _ = find(lambda nd, b: '取消' in b or '关闭' in b)
    if dis:
        pi.tap(dis['cx'], dis['cy'], 1.5)

    # ⑤ 删除还原
    row, b = find(lambda nd, b: NAME in b and '添加' not in b and '已删除' not in b)
    if row:
        dele, b2 = find(lambda nd, b: b.strip().startswith('删除'))
        if dele is None:
            # 删除按钮在卡片右下角，坐标法兜底
            pi.tap(3045, 300, 1.2)
            dele, b2 = find(lambda nd, b: b.strip().startswith('删除'))
        if dele:
            pi.tap(dele['cx'], dele['cy'], 1.5)
            d2, b3 = find(lambda nd, b: b.strip().startswith('删除'), tag='pw6_c')
            if d2:
                pi.tap(d2['cx'], d2['cy'], 1.8)
        time.sleep(2.0)
    log('删除后: %s' % [x[:60] for x in texts('pw6_del') if '未配置' in x or NAME in x][:3])
    tp.shot('pw6_02_cleanup')
    log('done')
finally:
    srv.terminate()
    try:
        srv.wait(timeout=10)
    except Exception:
        srv.kill()
    subprocess.run([ADB, '-s', SER, 'reverse', '--remove', 'tcp:8899'], capture_output=True, timeout=30)
    log('mock stopped；adb reverse removed')

# ⑥ mock 日志摘录（证明发现/DCR/授权 URL）
try:
    lines = io.open(LOG, encoding='utf-8').read().splitlines()
    keep = [x for x in lines if any(k in x for k in ('oauth', 'register', 'authorize', 'protected-resource', '401'))]
    log('mock log（%d 行，摘录 %d）:' % (len(lines), len(keep)))
    for x in keep[:12]:
        log('  ' + x[:200])
except Exception as e:
    log('mock log 读取失败：%r' % e)

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
