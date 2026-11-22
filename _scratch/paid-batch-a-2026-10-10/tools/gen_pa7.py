import io

p = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\pa6_compact.py'
s = io.open(p, encoding='utf-8').read()
s = s.replace('/a3big.jsonl', '/a3big2.jsonl')
s = s.replace("export_and_pull_diag('a3')", "export_and_pull_diag('a3x2')")
s = s.replace('pa6_', 'pa7_')
s = s.replace('=== PA6', '=== PA7')
io.open(r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\pa7_compact2x.py',
        'w', encoding='utf-8', newline='\n').write(s)
print('made pa7_compact2x.py')
