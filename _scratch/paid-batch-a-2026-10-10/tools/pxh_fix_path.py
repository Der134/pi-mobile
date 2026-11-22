import io

P = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\pxh_a13_recheck.py'
s = io.open(P, encoding='utf-8').read()
old = "SHOTS = r'F:\\workspace\\pi-mobile\\_scratch\\paid-batch-a-2026-10-10\\shots'"
new = "SHOTS = r'F:\\workspace\\pi-mobile\\_scratch\\scheme-sweep-2026-10-08\\shots'"
assert old in s, 'anchor missing'
io.open(P, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))
print('SHOTS 路径已修正')
