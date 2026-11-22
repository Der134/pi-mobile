import io
import re

p = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots\pd2_export.xml'
s = io.open(p, encoding='utf-8', errors='ignore').read()
print('file bytes', len(s))
for m in re.finditer(r'(?:text|content-desc)="([^"]*(?:Bad state|导出)[^"]*)"', s):
    print('|', m.group(1).replace('&#10;', ' / ')[:400])
