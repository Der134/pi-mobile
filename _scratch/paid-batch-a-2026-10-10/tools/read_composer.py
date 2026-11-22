import io
import re

p = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots\pa17_xml.xml'
s = io.open(p, encoding='utf-8', errors='ignore').read()
nodes = [m.group(0) for m in re.finditer(r'<node[^>]*>', s)]
print('nodes', len(nodes))
for t in nodes:
    if 'EditText' in t or '输入消息' in t:
        attrs = dict(re.findall(r'([a-zA-Z-]+)="([^"]*)"', t))
        print({k: attrs.get(k) for k in
               ('class', 'text', 'content-desc', 'hint', 'resource-id', 'clickable', 'focusable', 'bounds')})
