# -*- coding: utf-8 -*-
"""修正 v1.3.8 新增代码注释里的主题名（只改注释，不改行为）。

名字以 theme_specs.dart 的 nameZh 为准（2026-10-12 回源 grep 结果）。
先校验每处出现次数，全部符合才写盘；任一不符则整体中止、零写入。
"""
import io

ROOT = r'F:\workspace\pi-mobile\pipocket\app\lib\ui'
EDITS = {
    'theme_specs.dart': [
        ('现代扁平 2.0', '现代纯平', 1),
        ('维度分层', '多维分层', 1),
        ('软态进化', '新拟态进化', 1),
        ('主视觉驱动', '主角中心', 1),
        ('有机自然', '有机亲自然', 1),
    ],
    'theme_effects.dart': [
        ('现代扁平 2.0', '现代纯平', 1),
        ('维度分层', '多维分层', 1),
        ('软态进化', '新拟态进化', 1),
        ('主视觉驱动', '主角中心', 1),
        ('有机自然', '有机亲自然', 1),
    ],
}

texts = {}
all_ok = True
for fn, reps in EDITS.items():
    s = io.open(ROOT + '\\' + fn, encoding='utf-8', newline='').read()
    texts[fn] = s
    for old, new, want in reps:
        c = s.count(old)
        print('%-20s %-14s -> %-10s count=%d (want %d)' % (fn, old, new, c, want))
        if c != want:
            all_ok = False

if not all_ok:
    print('ABORTED: 出现次数不符，零写入')
else:
    for fn, reps in EDITS.items():
        s = texts[fn]
        for old, new, _ in reps:
            s = s.replace(old, new)
        io.open(ROOT + '\\' + fn, 'w', encoding='utf-8', newline='').write(s)
    print('OK: 注释已修正（两文件）')
