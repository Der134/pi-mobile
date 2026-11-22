import glob
import io
import re

base = r'F:\workspace\pi-mobile\pipocket\app\lib'
hits = []
for f in glob.glob(base + r'\**\*.dart', recursive=True):
    s = io.open(f, encoding='utf-8', errors='ignore').read()
    for m in re.finditer(r"'bento'", s):
        line_no = s[:m.start()].count('\n') + 1
        line = s.split('\n')[line_no - 1].strip()
        hits.append('%s:%d: %s' % (f.split('lib\\')[-1], line_no, line[:110]))
print('=== 所有 "bento" 出现 ===')
for x in hits:
    print(' ', x)

print()
print('=== tokens.dart 里 ov 的来源 ===')
s = io.open(base + r'\ui\tokens.dart', encoding='utf-8').read()
for m in re.finditer(r'.*\bov\b.*', s):
    line_no = s[:m.start()].count('\n') + 1
    if line_no < 380:
        print('  %d: %s' % (line_no, m.group(0).strip()[:110]))
