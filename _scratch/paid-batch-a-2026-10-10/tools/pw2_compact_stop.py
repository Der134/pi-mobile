# ruff: noqa
"""PW2（v1.2.36 真机复核 #2）：压缩期间「停止压缩」可见且真的取消（A3 残余，用户 2026-10-10 拍板）。

零计费手法（沿用 §14）：httpProxy 指向黑洞 127.0.0.1:9 + 空闲超时 30 秒 ⇒ 请求出不了设备。
判据：① 点「压缩」后 dump 出现 content-desc=`停止压缩`；② 点它 ⇒ 出现 `已取消压缩（上下文未改动）`；
      ③ 停止键回屏为「发送」（`_compacting` 已复位）。
纪律：每步断言前台；结束还原 httpProxy/超时 + 重启引擎 + 引擎页。
"""
import io
import sys
import time

import tp  # pyright: ignore[reportMissingImports]
import pi  # pyright: ignore[reportMissingImports]
import w2_walkthrough as W  # pyright: ignore[reportMissingImports]

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pw2_compact_stop.txt'
LAND = (3200, 2136)
COMPOSER = (1735, 1970)
TIMEOUT_CHIP = (2963, 373)      # 「5 分钟（默认）」值芯片（pe1 标定）
PROXY_ROW = (2022, 255)         # HTTP 代理 行（pe1 标定）
BLACKHOLE = 'http://127.0.0.1:9'
L = []


def log(m):
    L.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def texts(tag='pw2'):
    return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            for nd in pi.nodes(pi.dump(tag))]


def require_app():
    for _ in range(6):
        if 'pipocket' in pi.focused():
            return True
        time.sleep(0.8)
        pi.awake_foreground()
    return False


def type_send(text, wait=6.0):
    pi.tap(*COMPOSER, 1.2)
    pi.sh('input', 'text', text.replace(' ', '%s'))
    time.sleep(0.9)
    pi.sh('input', 'keyevent', '66')
    time.sleep(wait)


def network_page():
    pi.tap(95, 772, 1.8)
    W.tap_label('网络', region=(100, 200, 1400, 2300), maxarea=900 * 220)
    time.sleep(1.0)


def restart_engine():
    pi.tap(95, 310, 1.8)
    ok, _ = W.tap_label('停止引擎', region=(1900, 200, 3200, 2136))
    time.sleep(4.0)
    ok2, _ = W.tap_label('启动引擎', region=(900, 200, 3200, 2136))
    time.sleep(10.0)
    return ok, ok2


def set_timeout_30s():
    pi.tap(*TIMEOUT_CHIP, 1.6)
    for nd in pi.clickables(pi.dump('pw2_opts')):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        if '30 秒' in b:
            pi.tap(nd['cx'], nd['cy'], 1.5)
            return b[:20]
    return None


def set_proxy_blackhole():
    pi.tap(*PROXY_ROW, 2.0)
    pi.tap(1600, 1100, 1.0)
    pi.sh('input', 'text', BLACKHOLE)
    time.sleep(0.8)
    ok, box = W.tap_label('确定', region=(900, 200, 3200, 2136))
    if not ok:
        ok, box = W.tap_label('保存', region=(900, 200, 3200, 2136))
    time.sleep(1.5)
    return ok, [x for x in texts('pw2_net') if '127.0.0.1' in x][:2]


def clear_proxy():
    pi.tap(*PROXY_ROW, 2.0)
    pi.tap(1600, 1100, 1.0)
    pi.sh('input', 'keyevent', '123')
    for _ in range(40):
        pi.sh('input', 'keyevent', '67')
    time.sleep(0.6)
    ok, _ = W.tap_label('确定', region=(900, 200, 3200, 2136))
    if not ok:
        W.tap_label('保存', region=(900, 200, 3200, 2136))
    time.sleep(1.2)


def restore_timeout_default():
    pi.tap(*TIMEOUT_CHIP, 1.6)
    for nd in pi.clickables(pi.dump('pw2_opts2')):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        if '默认' in b or '5 分钟' in b:
            pi.tap(nd['cx'], nd['cy'], 1.5)
            return b[:20]
    return None


def find_desc(desc):
    for nd in pi.nodes(pi.dump('pw2_find')):
        b = (nd.get('content-desc') or '')
        if desc in b:
            return nd
    return None


log('=== PW2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if not require_app():
    log('!! 前台不是 pipocket，终止')
    raise SystemExit(1)
if pi.shot_size() != LAND:
    pi.rotate('landscape')
    time.sleep(1.5)
log('focus=%s size=%s' % (pi.focused(), pi.shot_size()))

# ① 黑洞代理 + 30s 超时 → 重启引擎（先设，避免 /import 后重启丢会话）
network_page()
log('超时=%r' % set_timeout_30s())
ok, readback = set_proxy_blackhole()
log('代理设置=%s 回读=%s' % (ok, readback))
log('重启引擎 -> %r' % (restart_engine(),))
if not require_app():
    log('!! 重启后前台不是 pipocket')

# ② /import 大会话夹具（零成本）
pi.tap(95, 616, 1.6)
type_send('/import /sdcard/Download/a3big.jsonl', wait=8.0)
imp = [x for x in texts('pw2_import') if '导入' in x]
log('import: %s' % [x[:120] for x in imp][:3])
W.shot('pw2_00_imported')

# ③ 触发「立即压缩」
xml = pi.dump('pw2_menu')
more = None
for nd in pi.clickables(xml):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
    if '更多' in b and nd['box'][1] < 330:
        more = nd
        break
if more:
    pi.tap(more['cx'], more['cy'], 2.0)
ok1, box1 = W.tap_label('立即压缩', region=(600, 200, 3200, 2136))
log('立即压缩 -> %s %s' % (ok1, box1))
time.sleep(1.5)
ok2, box2 = W.tap_label('压缩', region=(600, 200, 3200, 2136), maxarea=900 * 200)
log('确认压缩 -> %s %s' % (ok2, box2))

# ④ 轮询等「停止压缩」停止键（压缩 RPC 在飞）
t0 = time.time()
stop = None
while time.time() - t0 < 25:
    stop = find_desc('停止压缩')
    if stop:
        break
    time.sleep(0.4)
if stop:
    log('t=%.1fs 找到停止键 desc=%r box=%s' % (time.time() - t0, (stop.get('content-desc') or '')[:20], stop['box']))
    W.shot('pw2_01_compacting')
    pi.tap(stop['cx'], stop['cy'], 1.2)
    # ⑤ 轮询取消回执
    t1 = time.time()
    hit = None
    while time.time() - t1 < 12:
        ts = texts('pw2_cancel')
        for x in ts:
            if '已取消压缩' in x or '压缩完成' in x or '压缩失败' in x:
                hit = x
                break
        if hit:
            break
        time.sleep(0.5)
    log('t=%.1fs 取消回执=%r' % (time.time() - t1, hit))
    W.shot('pw2_02_after_stop')
    back = find_desc('发送')
    log('停止键已回屏为「发送」=%s' % (back is not None))
else:
    log('!! 25s 内未找到「停止压缩」')

# ⑥ 还原：清代理 + 超时回默认 + 重启引擎
network_page()
clear_proxy()
log('超时还原=%r' % restore_timeout_default())
log('还原后网络页: %s' % [x for x in texts('pw2_net3') if 'httpProxy' in x or '分钟' in x][:3])
log('重启引擎（还原）-> %r' % (restart_engine(),))
log('focus=%s accel=%s' % (pi.focused(), pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip()))
pi.restore_rotation()
log('done')

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
