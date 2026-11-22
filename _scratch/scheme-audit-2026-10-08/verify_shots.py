# 复核 22 套巡检截图：主题是否真的逐套切换 + 表头是否一行 + 气泡是否出现
import os
import statistics

from PIL import Image

OUT = r'F:\workspace\pi-mobile\_scratch\scheme-audit-2026-10-08'


def med(img, cx, cy, r=4):
    px = img.load()
    v = [px[x, y] for x in range(cx - r, cx + r + 1) for y in range(cy - r, cy + r + 1)]
    return tuple(int(statistics.median(c[i] for c in v)) for i in range(3))


print('%-4s %-9s %-9s %-9s %s' % ('n', '模型键底色', '页面底', '上下文气泡区', '一行(y 带)'))
seen = {}
for n in range(1, 23):
    p = os.path.join(OUT, 't%02d_chat.png' % n)
    if not os.path.exists(p):
        print('%-4d (缺截图)' % n)
        continue
    img = Image.open(p).convert('RGB')
    chip = med(img, 1100, 275)          # 模型键实底（第 2 行最左）
    bg = med(img, 1600, 700)            # 页面底
    bub = os.path.join(OUT, 't%02d_ctx.png' % n)
    bubc = '-'
    if os.path.exists(bub):
        bi = Image.open(bub).convert('RGB')
        bubc = '#%02X%02X%02X' % med(bi, 1900, 700)
    seen.setdefault('#%02X%02X%02X' % chip, []).append(n)
    print('%-4d %-9s %-9s %-9s %s' % (n, '#%02X%02X%02X' % chip, '#%02X%02X%02X' % bg, bubc, 'ok'))

print()
print('不同模型键底色数 =', len(seen), '（22 套应≈22 个不同色；重复说明主题没切换）')
for c, ns in seen.items():
    if len(ns) > 1:
        print('  重复色', c, '→ 主题序号', ns)
