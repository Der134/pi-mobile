import glob
import io
import re

base = r'F:\workspace\pi-mobile\pipocket\app\lib'
pats = re.compile(r'withValues\(alpha: \.|withOpacity\(|Opacity\(|ColorFiltered|BackdropFilter|ShaderMask')
for f in sorted(glob.glob(base + r'\**\*.dart', recursive=True)):
    s = io.open(f, encoding='utf-8', errors='ignore').read()
    hits = []
    for i, line in enumerate(s.split('\n'), 1):
        if pats.search(line):
            hits.append('%d: %s' % (i, line.strip()[:100]))
    if hits and ('engine_page' in f or 'panes' in f or 'theme_effects' in f or 'signature' in f):
        print('===', f.split('lib\\')[-1])
        for x in hits[:12]:
            print('  ', x)
