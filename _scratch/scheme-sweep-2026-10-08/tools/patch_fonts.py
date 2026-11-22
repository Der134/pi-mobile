# -*- coding: utf-8 -*-
"""按稿校准签名组件字号（量测见 tools/textprobe.py）。

稿实测（cap-height/行高反推，08/13/07/21 四套一致）：
  标签 ≈ 9dp ｜ 值 ≈ 12.5dp ｜ 副行 ≈ 8.5dp ｜ 05 窄槽巨型值 ≈ 26dp
"""
import io

p = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_signature.dart'
s = io.open(p, encoding='utf-8').read()

subs = [
    # 皮肤默认字号（覆盖 06/07/08/09/10/11/15/16/18/19/21/22）
    ("    this.labelSize = 9.5,", "    this.labelSize = 9,"),
    ("    this.valueSize = 17,", "    this.valueSize = 13,"),
    ("    this.subSize = 9,", "    this.subSize = 8.5,"),
    # 13 高管驾驶舱：稿实测同样是 12.5dp（此前误设 20）
    ("          valueSize: 20,\n          subColor: t.text3,", "          valueSize: 13,\n          subColor: t.text3,"),
    # 05 巨型值：稿窄槽实测 h=19 → ≈26dp（此前 30）
    ("            style: piTitle(t, size: 30, weight: FontWeight.w800, color: t.text, applyScale: false)),",
     "            style: piTitle(t, size: 26, weight: FontWeight.w800, color: t.text, applyScale: false)),"),
    # 图标字号随值缩小
    ("Text(s.iconChars[i], style: piText(t, size: s.tight ? 10 : 12, color: valueC)),",
     "Text(s.iconChars[i], style: piText(t, size: s.tight ? 9 : 11, color: valueC)),"),
    # 行距：稿标签→值 ≈4dp、值→副行 ≈2dp
    ("            SizedBox(height: s.tight ? 1 : 3),", "            SizedBox(height: s.tight ? 3 : 4),"),
    # 06 flat 不再走 tight 的 1px 行距
    ("          labelSize: 10,\n          tight: true,", "          labelSize: 9,\n          tight: true,"),
]

for a, b in subs:
    if a not in s:
        raise SystemExit('MISS: %r' % a[:70])
    s = s.replace(a, b, 1)

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('font calibration patched OK')
