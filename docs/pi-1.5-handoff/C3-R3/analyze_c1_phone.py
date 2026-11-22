import pathlib,json,xml.etree.ElementTree as E,hashlib
d=pathlib.Path(__file__).parent/'phone-c1-manual'
root=E.parse(d/'response-0.xml');nodes=[]
for n in root.iter('node'):
 a=n.attrib;v=(a.get('text','')+' '+a.get('content-desc','')).strip()
 if any(x in v for x in ('c1_multi','C1 final','FINAL-','partial-','图','image','失败')):
  nodes.append({'class':a.get('class'),'text':a.get('text'),'description':a.get('content-desc'),'bounds':a.get('bounds')})
requests=[]
p=d/'server/requests.jsonl'
if p.exists():
 for line in p.read_text(encoding='utf8').splitlines():
  x=json.loads(line);requests.append({'serial':x.get('serial'),'mode':x.get('mode'),'followup':x.get('followup'),'deliberateDisconnect':x.get('deliberateDisconnect'),'response_sha256':hashlib.sha256(x['response'].encode()).hexdigest()})
out={'sse_requests':requests,'visible_nodes':nodes,'limits':'UI snapshot can omit off-screen cards and intermediate frames; no EngineService raw RPC or pending counts captured.'}
(d/'observations.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(out,ensure_ascii=False))
