import io

p = r'F:\workspace\pi-mobile\CHANGELOG.md'
lines = io.open(p, encoding='utf-8').read().split('\n')
out = []
removed = 0
for i, ln in enumerate(lines):
    if (ln.startswith('  上一里程碑 = `c3b76e2`')
            and i > 0 and lines[i - 1].startswith('  上一里程碑 = `52368e5`')):
        removed += 1
        continue
    out.append(ln)
print('removed duplicate lines =', removed)
io.open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))

# 版本总表：确认 v1.2.15 行紧跟表头
s = io.open(p, encoding='utf-8').read()
idx = s.find('## 版本总表')
seg = s[idx:idx + 700]
print('--- 版本总表前 3 行 ---')
for ln in seg.split('\n')[:5]:
    print(ln[:150])
print('v1.2.15 row present =', '| **v1.2.15 / 204** |' in s)
print('五十二期 present =', '（五十二期）' in s)
print('五十一期 present =', '（五十一期）' in s)
