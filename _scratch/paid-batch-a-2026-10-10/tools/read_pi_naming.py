import io
import re

p = (r'F:\workspace\pi-mobile\_scratch\pi-dist-inspect-2026-10-09\pi-apk\dist\bundle\chunks'
     r'\chunk-H33F2TZD.js')
lines = io.open(p, encoding='utf-8', errors='ignore').read().split('\n')
for i, ln in enumerate(lines, 1):
    if 'set_session_name' in ln:
        print('--- line', i, 'len', len(ln))
        for m in re.finditer(r'.{260}set_session_name.{320}', ln):
            print(m.group(0).replace('\\n', ' ')[:700])
        break
# 同文件里找 sessionName 的读写
hits = [i for i, ln in enumerate(lines, 1) if 'sessionName' in ln or 'session_name' in ln]
print('sessionName/session_name 命中行:', hits[:12])
for i in hits[:4]:
    ln = lines[i - 1]
    print('--- line', i)
    for m in re.finditer(r'.{120}(?:sessionName|session_name).{200}', ln):
        print('   ', m.group(0).replace('\\n', ' ')[:420])
