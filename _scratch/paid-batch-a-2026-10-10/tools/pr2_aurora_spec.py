import io
import re

s = io.open(r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart', encoding='utf-8').read()
i = s.find("id: 'aurora'")
print('=== aurora spec 片段（含阴影字段）===')
seg = s[i:i + 3000]
for key in ('shadow:', 'shadowStrong:', 'btnShadow:', 'inputShadow:'):
    j = seg.find(key)
    if j < 0:
        print(key, '→ 未在该片段出现')
    else:
        print(key, '→', seg[j:j + 200].replace('\n', ' ')[:190])
print()
print('=== PiShadowSpec 定义 ===')
k = s.find('class PiShadowSpec')
print(s[k:k + 700])
