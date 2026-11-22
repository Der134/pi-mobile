# 从 uiautomator dump 提取表头按键坐标（AGENTS §5.3：坐标一律来自 dump）
import io
import re
import sys

d = r'F:\workspace\pi-mobile\_scratch\pixel-2026-10-08'
s = io.open(d + r'\ui.xml', encoding='utf-8').read()
pat = re.compile(r'text="([^"]{1,30})"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"')
seen = set()
for m in pat.finditer(s):
    txt = m.group(1)
    x1, y1, x2, y2 = map(int, m.groups()[1:])
    if y1 > 420:
        continue
    key = (txt, x1, y1)
    if key in seen:
        continue
    seen.add(key)
    print('%-24s center=(%d,%d)  bounds=(%d,%d)-(%d,%d)' % (txt, (x1 + x2) // 2, (y1 + y2) // 2, x1, y1, x2, y2))
print('--- 顶层节点（容器）---')
for m in re.finditer(r'class="([^"]+)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', s):
    x1, y1, x2, y2 = map(int, m.groups()[1:])
    if y1 < 260 and y2 - y1 > 40 and (y2 - y1) < 300:
        print('%-40s bounds=(%d,%d)-(%d,%d)' % (m.group(1), x1, y1, x2, y2))
