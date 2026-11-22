# F2 真机证据：整页健康度（非白比）+ sha256（判据沿用 LESSONS L25：每 3 像素采样，r/g/b 任一 <244 记非白）
import hashlib
import os
import sys

from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))


def nonwhite(path):
    im = Image.open(path).convert('RGB')
    px = im.load()
    w, h = im.size
    n = tot = 0
    for x in range(0, w, 3):
        for y in range(0, h, 3):
            r, g, b = px[x, y]
            tot += 1
            if r < 244 or g < 244 or b < 244:
                n += 1
    return round(n / float(tot), 4)


for name in sorted(os.listdir(D)):
    if not name.endswith('.png'):
        continue
    p = os.path.join(D, name)
    sha = hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
    print('%-16s %-10s %-8s %s' % (name, os.path.getsize(p), nonwhite(p), sha))
