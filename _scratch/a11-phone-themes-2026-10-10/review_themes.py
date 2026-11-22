"""A11 手机侧 22 套主题截图复核（自动化部分）。

判据：
  ① 非白像素比 —— 太低（< 8%）判「疑似空白页」（AGENTS §5.2 的整页空白坑）；
  ② 每张图的**主色签名**（4×4 分块平均色量化）—— 用于证明「不同主题确实换色」，
     并要求 22 张里出现足够多的互异签名（阈值：≥ 12 个不同签名）。
  ③ 顶部/底部色调取均值，供人工比对主题身份。

用法：python review_themes.py <目录>
"""
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

d = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
files = sorted(d.glob('theme-*.png'))
if not files:
    print('no theme-*.png')
    sys.exit(1)


def metrics(p):
    im = Image.open(p).convert('RGB')
    w, h = im.size
    small = im.resize((64, 64))
    px = list(small.getdata())
    # 非白：任一通道 < 240 视为非白
    nonwhite = sum(1 for r, g, b in px if r < 240 or g < 240 or b < 240)
    ratio = nonwhite / len(px)
    # 4x4 分块平均（签名的粗粒度）
    sig = []
    for by in range(4):
        for bx in range(4):
            block = [px[(by * 16 + y) * 64 + bx * 16 + x] for y in range(16) for x in range(16)]
            mr = sum(c[0] for c in block) // len(block)
            mg = sum(c[1] for c in block) // len(block)
            mb = sum(c[2] for c in block) // len(block)
            sig.append((mr // 24, mg // 24, mb // 24))
    mean = tuple(sum(c[i] for c in px) // len(px) for i in range(3))
    return w, h, ratio, sig, mean


rows = []
sigs = Counter()
for f in files:
    w, h, ratio, sig, mean = metrics(f)
    sigs[tuple(sig)] += 1
    tag = 'OK  ' if ratio >= 0.08 else 'BLANK?'
    rows.append((f.name, w, h, ratio, mean, tag))

print(f'{"文件":<16}{"尺寸":<13}{"非白%":>7}  平均RGB        判定')
for name, w, h, ratio, mean, tag in rows:
    print(f'{name:<16}{str(w)+"x"+str(h):<13}{ratio*100:>6.1f}%  {str(mean):<15}{tag}')

distinct = len(sigs)
low = [r[0] for r in rows if r[3] < 0.08]
print()
print(f'截图数 = {len(rows)}；互异主色签名 = {distinct}；疑似空白 = {len(low)} {low}')
print('PASS' if (len(rows) >= 20 and distinct >= 12 and not low) else 'CHECK')
