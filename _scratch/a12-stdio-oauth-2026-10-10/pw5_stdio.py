# ruff: noqa
"""PW5：A12/B17 残余 —— App UI「添加 stdio Server」+「删除」真机验证（纯 shell mock，零依赖零成本）。

前置：`/sdcard/Download/mcpmock/shmock.sh` 已推送并在设备上单测通过
（initialize → tools/list → tools/call ⇒ SHMOCK:A12STDIO）。
判据：① stdio 表单可填且保存成功（`已保存并重启引擎：probe-stdio`）；
      ② 重启后列表出现 `probe-stdio` 且引擎真连上（`运行态工具`/`已连接`）；
      ③ 删除后回到 `未配置 MCP 服务器` + 无残留。
"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools')
import tp  # pyright: ignore[reportMissingImports]
import pi  # pyright: ignore[reportMissingImports]

OUT = r'F:\workspace\pi-mobile\_scratch\a12-stdio-oauth-2026-10-10\pw5_stdio.txt'
NAME = 'probe-stdio'
CMD = '/system/bin/sh'
ARGS = '/sdcard/Download/mcpmock/shmock.sh'
L = []


def log(m):
    L.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def texts(tag='pw5'):
    return [((nd.get('content-desc') or '') + ' | ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            for nd in pi.nodes(pi.dump(tag))]


def find(pred, tag='pw5f'):
    for nd in pi.clickables(pi.dump(tag)):
        b = ((nd.get('content-desc') or '') + ' | ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        if pred(nd, b):
            return nd, b
    return None, None


def edits(tag='pw5e'):
    out = []
    for nd in pi.nodes(pi.dump(tag)):
        if nd.get('class', '').endswith('EditText'):
            out.append(nd)
    return sorted(out, key=lambda n: n['box'][1])


log('=== PW5 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
    time.sleep(1.2)

# ① 打开添加抽屉（当前已在「MCP 服务器管理」页；先回该页取干净状态）
add, b = find(lambda nd, b: '添加 Server' in b)
if add is None:
    log('!! 未找到「添加 Server」（当前页: %s）' % [x[:40] for x in texts() if x][:6])
    raise SystemExit(1)
pi.tap(add['cx'], add['cy'], 1.5)
stdio, b = find(lambda nd, b: 'stdio' in b)
log('菜单项 = %r' % (b[:40] if b else None))
if stdio is None:
    log('!! 未找到「添加 stdio Server」')
    raise SystemExit(1)
pi.tap(stdio['cx'], stdio['cy'], 1.8)

# ② 填三字段（每次聚焦前重新 dump；IME 会顶偏弹层）
for value, idx, label in [(NAME, 0, '标识'), (CMD, 1, '命令'), (ARGS, 2, '参数')]:
    es = edits()
    log('%s 字段数=%d' % (label, len(es)))
    if len(es) <= idx:
        log('!! 字段不足（%s）' % label)
        raise SystemExit(1)
    nd = es[idx]
    pi.tap(nd['cx'], nd['cy'], 1.0)
    pi.sh('input', 'text', value)
    time.sleep(0.5)
    # 回读字段内容
    es2 = edits()
    got = (es2[idx].get('text') or '') if len(es2) > idx else ''
    log('  %s = %r' % (label, got))

save, b = find(lambda nd, b: '保存并重启引擎生效' in b)
log('保存按钮 = %r' % (b[:30] if b else None))
if save:
    pi.tap(save['cx'], save['cy'], 2.0)
time.sleep(3.0)
ts = texts('pw5_after_save')
log('保存回执: %s' % [x[:80] for x in ts if '保存' in x or '失败' in x][:3])

# ③ 等引擎重启 + 列表
time.sleep(18.0)
for i in range(6):
    ts = texts('pw5_list%d' % i)
    row = [x for x in ts if NAME in x]
    if row:
        break
    time.sleep(4.0)
ts = texts('pw5_final')
log('列表含 %s: %s' % (NAME, [x[:100] for x in ts if NAME in x][:3]))
log('连接态: %s' % [x[:100] for x in ts if '已连接' in x or '运行态工具' in x or '错误' in x][:4])
tp.shot('pw5_01_stdio_added')

# ④ 删除该服务器（点行 → 删除 → 确认）
row, b = find(lambda nd, b: NAME in b and '添加' not in b)
log('行 = %r' % (b[:60] if b else None))
if row:
    pi.tap(row['cx'], row['cy'], 1.8)
    dele, b2 = find(lambda nd, b: '删除' in b)
    log('删除入口 = %r' % (b2[:40] if b2 else None))
    if dele:
        pi.tap(dele['cx'], dele['cy'], 1.5)
        # 确认框：点「删除」按行容器中心
        ts = texts('pw5_confirm')
        log('确认框: %s' % [x[:60] for x in ts if '删除' in x or '移除' in x][:3])
        dele2, b3 = find(lambda nd, b: '删' in b, tag='pw5_confirm2')
        if dele2:
            pi.tap(dele2['cx'], dele2['cy'], 1.8)
        time.sleep(2.0)
        ts = texts('pw5_after_del')
        log('删除后: %s' % [x[:60] for x in ts if '未配置' in x or NAME in x][:3])
tp.shot('pw5_02_after_delete')
log('done')

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
