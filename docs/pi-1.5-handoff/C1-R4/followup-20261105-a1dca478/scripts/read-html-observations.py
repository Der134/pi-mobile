from init import *
import re,html
for name in ['html-viewport','html-viewport-v2']:
 s=(out/'logs'/f'{name}.stdout').read_text(encoding='utf8');m=re.search(r'<pre id="followup-observed"[^>]*>(.*?)</pre>',s,re.S)
 print(name,html.unescape(m[1]) if m else 'missing')
