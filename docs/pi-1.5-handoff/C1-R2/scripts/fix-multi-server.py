from run import *
p=OUT/'multi-v1/all.rpc.jsonl';print('originalBytes',p.stat().st_size)
s=(ROOT/'multi.mjs').read_text(encoding='utf-8-sig').replace('multi-v1','multi-v2').replace("body.messages.at(-1).role==='tool'","c.requests.length>0")
(ROOT/'multi-v2.mjs').write_text(s,encoding='utf-8')
