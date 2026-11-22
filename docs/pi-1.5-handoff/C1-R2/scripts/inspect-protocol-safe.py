from run import *
import collections
p=OUT/'protocol-r2-v1';files=list(p.glob('*.result.json'));print('result files',len(files));print('last',[(x.name,json.loads(x.read_text())['result']['stopReason']) for x in files[-4:]])
print((OUT/'logs/protocol-r2-v1.stderr').read_text(encoding='utf-8')[-2200:])
