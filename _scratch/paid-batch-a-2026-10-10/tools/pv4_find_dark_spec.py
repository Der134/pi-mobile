import io
import re

for p in (r'ui\theme_specs.dart', r'theme.dart', r'ui\tokens.dart'):
    f = r'F:\workspace\pi-mobile\pipocket\app\lib\\' + p
    s = io.open(f, encoding='utf-8', errors='ignore').read()
    lines = s.split('\n')
    print('\n===== %s =====' % p)
    for i, l in enumerate(lines):
        if re.search(r"aurora|_dark\b|darkVariant|copyWith\(|shadow", l) and not l.strip().startswith('///'):
            print('  %4d: %s' % (i + 1, l.strip()[:120]))
