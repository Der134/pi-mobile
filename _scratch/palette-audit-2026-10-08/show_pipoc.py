# 打印 PiPoC 规格块的字段名与内容，用于修正静态审计的字段映射
import io
import re

P = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'
s = io.open(P, encoding='utf-8').read()
m = re.search(r"id:\s*'pipoc'.*?\n\s*\),", s, re.S)
blk = m.group(0) if m else ''
keys = re.findall(r'(\w+):\s*(?:const\s+)?(?:Color\()?0x[0-9A-Fa-f]{8}', blk)
print('pipoc 块字段名:', sorted(set(keys)))
print('---')
print(blk[:1500])
