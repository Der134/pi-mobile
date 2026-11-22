import io

p = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\tp.py'
lines = io.open(p, encoding='utf-8').read().split('\n')
for i, ln in enumerate(lines):
    if ln.startswith('OUT = '):
        lines[i] = r"OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10'"
        print('patched line %d -> %s' % (i + 1, lines[i]))
io.open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
