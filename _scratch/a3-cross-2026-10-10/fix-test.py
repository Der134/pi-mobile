import pathlib
p = pathlib.Path(r'F:\workspace\pi-mobile\pipocket\app\test\logic\usage_metrics_test.dart')
t = p.read_text(encoding='utf-8')
subs = [
    ("check(s.stripSecondary == '1.0k tok · 缓存命中 0.0%', '底栏副串（截图格式）',",
     "check(s.stripSecondary == '1.1k tok · 缓存命中 0.0%', '底栏副串（截图格式）',"),
    ("    check(fmtDuration(3725) == '1 时 2 分', '时长：超一小时');",
     "    check(fmtDuration(3725) == '62 分 5 秒', '时长：超一小时仍用分（对齐截图口径）');"),
    ("a.addMessageUsage({'input': 5, 'output': 5});",
     "a.addMessageUsage({'output': 5}); // 只有输出 ⇒ 命中率无口径，应为 null"),
]
miss = 0
for old, new in subs:
    if old in t:
        t = t.replace(old, new, 1)
    else:
        miss += 1
        print('MISS', old[:50])
p.write_text(t, encoding='utf-8')
print('applied', len(subs) - miss, '/', len(subs))
