import io
import re

p = (r'F:\workspace\pi-mobile\_scratch\pi-dist-inspect-2026-10-09\pi-apk\dist\bundle\chunks'
     r'\chunk-H33F2TZD.js')
s = io.open(p, encoding='utf-8', errors='ignore').read()

for pat in ('case"get_state"', 'sessionName:', 'listSessions', 'get_sessions', 'list_sessions'):
    i = s.find(pat)
    print('=== %s @%d' % (pat, i))
    if i > 0:
        print(s[max(0, i - 260):i + 420].replace('\n', ' ')[:680])
    print()

# session_name 条目落盘格式
for m in list(re.finditer(r'type:"session_name"', s))[:3]:
    print('=== session_name entry @%d' % m.start())
    print(s[max(0, m.start() - 240):m.start() + 240].replace('\n', ' ')[:480])
