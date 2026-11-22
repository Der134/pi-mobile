import io
import re

p = (r'F:\workspace\pi-mobile\_scratch\pi-dist-inspect-2026-10-09\pi-apk\dist\bundle\chunks'
     r'\chunk-H33F2TZD.js')
s = io.open(p, encoding='utf-8', errors='ignore').read()

for pat in ('setSessionName(', 'getSessionName()', 'sessionName='):
    for m in list(re.finditer(re.escape(pat), s))[:4]:
        print('=== %s @%d' % (pat, m.start()))
        print(s[max(0, m.start() - 300):m.start() + 300].replace('\n', ' ')[:600])
        print()

# 头行/条目里带 name 的写法
for pat in ('name:",', 'name:name', '"name"'):
    hits = list(re.finditer(re.escape(pat), s))[:3]
    for m in hits:
        seg = s[max(0, m.start() - 160):m.start() + 160].replace('\n', ' ')
        if 'session' in seg.lower() or 'type:' in seg:
            print('=== %s @%d' % (pat, m.start()))
            print(seg[:340])
            print()
