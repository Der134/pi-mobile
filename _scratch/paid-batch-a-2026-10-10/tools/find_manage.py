import io
import re

p = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots\pm3_before.xml'
s = io.open(p, encoding='utf-8', errors='ignore').read()
print('bytes', len(s))
for kw in ('管理', 'MCP', 'mcp'):
    hits = [m.start() for m in re.finditer(re.escape(kw), s)]
    print('=== %s 命中 %d' % (kw, len(hits)))
    for h in hits[:6]:
        seg = s[max(0, h - 400):h + 120]
        b = re.findall(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', seg)
        print('   @%d bounds=%s  ...%s' % (h, b[-1] if b else None,
                                           seg[-160:].replace('\n', ' ')[:160]))
