# 全 22 套方案 × 逐页审计（自动）：用 uiautomator dump 定位元素，不猜坐标。
# 每套方案做 5 个检查点（对应"5 遍"的自动化可判定部分）：
#   ① 表头一行化：模型键/思考键/上下文/金额/条数 的 y 区间是否重叠
#   ② 上下文气泡：点上下文键 → 是否弹出 TITLE 文本节点
#   ③ 金额气泡：点金额键 → 是否弹出标题节点
#   ④ 引擎页可滚动到底：滑到底后仍能看到"停手/停止引擎"类按钮或最后一卡
#   ⑤ 设置页可达：导航列 + 首屏签名条存在
# 结果写 TSV，并保存每套方案的截图。
import io
import os
import re
import subprocess
import sys
import time

ADB = r'D:\Android\sdk\platform-tools\adb.exe'
T = '02888C1205441540'
OUT = r'F:\workspace\pi-mobile\_scratch\scheme-audit-2026-10-08'
os.makedirs(OUT, exist_ok=True)


def sh(*args, timeout=60):
    return subprocess.run([ADB, '-s', T, 'shell', *args], capture_output=True, timeout=timeout).stdout.decode('utf-8', 'ignore')


def tap(x, y, wait=1.6):
    sh('input', 'tap', str(int(x)), str(int(y)))
    time.sleep(wait)


def dump():
    sh('uiautomator', 'dump', '/sdcard/ui.xml')
    subprocess.run([ADB, '-s', T, 'pull', '/sdcard/ui.xml', OUT + r'\ui.xml'], capture_output=True)
    return io.open(OUT + r'\ui.xml', encoding='utf-8', errors='ignore').read()


def nodes(xml, min_y=0, max_y=100000):
    out = []
    for m in re.finditer(r'(?:text|content-desc)="([^"]{1,40})"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        t = m.group(1)
        x1, y1, x2, y2 = map(int, m.groups()[1:])
        if min_y <= y1 <= max_y:
            out.append((t, x1, y1, x2, y2))
    return out


def find(xml, pred, min_y=0, max_y=100000):
    for t, x1, y1, x2, y2 in nodes(xml, min_y, max_y):
        if pred(t):
            return ((x1 + x2) // 2, (y1 + y2) // 2, x1, y1, x2, y2)
    return None


def shot(name):
    sh('screencap', '-p', '/sdcard/s.png')
    subprocess.run([ADB, '-s', T, 'pull', '/sdcard/s.png', OUT + '\\' + name], capture_output=True)
    sh('rm', '/sdcard/s.png')


def open_picker():
    tap(80, 765, 2.0)                    # rail 设置
    x = dump()
    nav = find(x, lambda t: t.strip() == '外观')
    if nav:
        tap(nav[0], nav[1], 1.8)
    x = dump()
    btn = find(x, lambda t: '选择主题' in t)
    if btn:
        tap(btn[0], btn[1], 2.2)
        return True
    return False


def pick_theme(idx):
    """在已打开的选择器里点第 idx 张卡（按 `NN ` 前缀找）。"""
    for scr in range(4):
        x = dump()
        card = find(x, lambda t: re.match(r'^%02d\s' % idx, t.strip()) is not None)
        if card:
            tap(card[0], card[1], 1.8)
            return True
        sh('input', 'swipe', '1600', '1700', '1600', '600', '350')
        time.sleep(1.2)
    return False


def close_picker():
    x = dump()
    # ✕ 关闭：工具栏里 content-desc 常见「关闭/Close」，退回用固定坐标兜底
    b = find(x, lambda t: t.strip() in ('关闭', 'Close', '取消'), 0, 700)
    if b:
        tap(b[0], b[1], 1.2)
    else:
        tap(2326, 266, 1.2)


rows = []
for idx in range(1, 23):
    rec = {'theme': idx}
    if not open_picker():
        rec['err'] = 'picker-not-opened'
        rows.append(rec)
        continue
    if not pick_theme(idx):
        rec['err'] = 'card-not-found'
        close_picker()
        rows.append(rec)
        continue
    close_picker()
    # ① 表头一行化 + ② ③ 气泡
    tap(80, 625, 1.6)                    # rail 聊天
    x = dump()
    row2 = [n for n in nodes(x, 200, 420) if re.match(r'^(\d+%|\$|上下文|\d+ 条|思考|团队|[\w\-\.· ]{3,})$', n[0].strip())]
    ys = [(n[2], n[4]) for n in row2]
    rec['row2_items'] = len(ys)
    rec['row2_one_line'] = bool(ys) and (max(a for a, _ in ys) < min(b for _, b in ys) + 12)
    shot('t%02d_chat.png' % idx)
    ctx = find(x, lambda t: t.strip().startswith('上下文'))
    if ctx:
        tap(ctx[0], ctx[1], 1.6)
        y = dump()
        rec['ctx_bubble'] = bool(find(y, lambda t: '上下文统计' in t))
        tap(1700, 700, 0.8)
    cost = find(x, lambda t: re.match(r'^\$', t.strip()) is not None)
    if cost:
        tap(cost[0], cost[1], 1.6)
        y = dump()
        rec['cost_bubble'] = bool(find(y, lambda t: '金额统计' in t))
        tap(1700, 700, 0.8)
    # ④ 引擎页
    tap(80, 330, 2.0)
    for _ in range(4):
        sh('input', 'swipe', '1600', '1600', '1600', '500', '350')
        time.sleep(0.6)
    y = dump()
    rec['engine_tail'] = bool(find(y, lambda t: ('供应商凭据' in t) or ('前往设置' in t) or ('内嵌引擎自检' in t)))
    shot('t%02d_engine.png' % idx)
    # ⑤ 设置页
    tap(80, 765, 2.0)
    y = dump()
    rec['settings_nav'] = bool(find(y, lambda t: t.strip() in ('模型', '内置工具', '外观')))
    shot('t%02d_settings.png' % idx)
    rows.append(rec)
    print(idx, rec, flush=True)

# 恢复 21 PiPoC
if open_picker():
    pick_theme(21)
    close_picker()

cols = ['theme', 'row2_items', 'row2_one_line', 'ctx_bubble', 'cost_bubble', 'engine_tail', 'settings_nav', 'err']
with io.open(OUT + r'\report.tsv', 'w', encoding='utf-8', newline='\n') as f:
    f.write('\t'.join(cols) + '\n')
    for r in rows:
        f.write('\t'.join(str(r.get(c, '')) for c in cols) + '\n')
print('DONE', OUT + r'\report.tsv')
