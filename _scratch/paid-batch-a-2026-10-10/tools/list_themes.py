import io
import re

s = io.open(r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart', encoding='utf-8').read()
specs = re.findall(r"id: '([^']+)',\s*\n\s*num: (\d+),\s*\n\s*nameZh: '([^']+)',\s*\n\s*nameEn: '([^']+)'", s)
print('specs =', len(specs))
lines = ['%2s | %-14s | %s' % (num, tid, zh) for tid, num, zh, en in specs]
io.open(r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\a13_themes.txt', 'w',
        encoding='utf-8').write('\n'.join(lines))
for l in lines:
    print(l.encode('unicode_escape').decode('ascii'))
