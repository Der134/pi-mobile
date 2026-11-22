# -*- coding: utf-8 -*-
"""跨套审计：设计稿里「停止引擎 / 强制重启」是否用**危险色（红）**。

用途：判定 06 的 强制重启(danger) / 停止引擎(neutral) 是否与设计体系相悖，
避免只按一套稿下结论。
"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image      # noqa: E402

REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
ROWS = [
    (5, 'exaggerated'), (6, 'flat'), (7, 'dimensional'), (8, 'softui'), (9, 'oled'),
    (10, 'hero'), (11, 'feature'), (12, 'story'), (13, 'executive'), (14, 'dense'),
    (15, 'organic'), (16, 'memphis'), (17, 'vaporwave'), (18, 'aurora'), (19, 'brutalism'),
    (20, 'skeuomorphic'), (21, 'pipoc'), (22, 'pipog'),
]


def reddish(img, box, thr=60):
    """box 内“红字/红边”像素占比（R 高、G/B 低）。"""
    sub = img.crop(box)
    px = sub.load()
    n = tot = 0
    for x in range(0, sub.width, 2):
        for y in range(0, sub.height, 2):
            r, g, b = px[x, y][:3]
            tot += 1
            if r > 140 and r - g > thr and r - b > thr:
                n += 1
    return n / float(tot) if tot else 0.0


print('| 套 | 4pane 右栏按钮区 红占比 | wide_engine 运行卡按钮区 红占比 |')
print('|---|---|---|')
for n, sid in ROWS:
    f4 = os.path.join(REND, '%s_tablet_wide_4pane.png' % sid)
    fe = os.path.join(REND, '%s_tablet_wide_engine.png' % sid)
    a = reddish(Image.open(f4).convert('RGB'), (950, 640, 1280, 850)) if os.path.exists(f4) else None
    b = reddish(Image.open(fe).convert('RGB'), (930, 170, 1270, 240)) if os.path.exists(fe) else None
    print('| %02d %s | %s | %s |' % (n, sid,
                                     '—' if a is None else '%.4f' % a,
                                     '—' if b is None else '%.4f' % b))

# 真机现状（v1.1.59 / 06）
DEV = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\06-flat\r2'
d4 = Image.open(os.path.join(DEV, 'wide_4pane.png')).convert('RGB')
de = Image.open(os.path.join(DEV, 'wide_engine_top.png')).convert('RGB')
S = 2.5
print('\n真机 06：4pane 右栏按钮区 红占比 = %.4f'
      % reddish(d4, (int(950 * S), int((640 + 31) * S), int(1280 * S), int((850 + 31) * S))))
print('真机 06：engine 运行卡按钮区 红占比 = %.4f'
      % reddish(de, (int(930 * S), int((170 + 27) * S), int(1270 * S), int((240 + 27) * S))))
