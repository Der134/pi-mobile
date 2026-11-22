import io
import re

p = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots\pd2_export.xml'
s = io.open(p, encoding='utf-8', errors='ignore').read()
for m in re.finditer(r'(?:text|content-desc)="([^"]*(?:Bad state|导出)[^"]*)"', s):
    t = m.group(1).replace('&#10;', ' / ')
    print('RAW :', t.encode('unicode_escape').decode('ascii')[:400])
    print('TEXT:', t[:200])
    print('---')
