import pathlib,xml.etree.ElementTree as E,json,hashlib
d=pathlib.Path(__file__).parent/'phone-c1-final-success'
rows=[]
for p in sorted(list(d.glob('response-*.xml'))+list(d.glob('review-scroll-*.xml'))):
 nodes=[]
 for n in E.parse(p).iter('node'):
  a=n.attrib;v=(a.get('text','')+' '+a.get('content-desc','')).strip()
  if any(x in v for x in ('c1_multi','C1 final','FINAL-','partial-','图片','失败')):
   nodes.append({'text':a.get('text'),'description':a.get('content-desc'),'bounds':a.get('bounds')})
 png=p.with_suffix('.png')
 rows.append({'xml':p.name,'png':png.name,'png_sha256':hashlib.sha256(png.read_bytes()).hexdigest() if png.exists() else None,'nodes':nodes})
(d/'visible-cards.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(rows,ensure_ascii=False))
