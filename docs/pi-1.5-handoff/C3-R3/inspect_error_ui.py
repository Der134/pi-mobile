import pathlib,xml.etree.ElementTree as E,json
d=pathlib.Path(__file__).parent/'phone-c1-trace-error'
rows=[]
for p in sorted(list(d.glob('response-*.xml'))+list(d.glob('review-scroll-*.xml'))):
 nodes=[]
 for n in E.parse(p).iter('node'):
  a=n.attrib;v=(a.get('text','')+' '+a.get('content-desc','')).strip()
  if any(x in v for x in ('c1_multi','C1 final','FINAL-','partial-','图片','失败','C1 error')):
   nodes.append({'text':a.get('text'),'description':a.get('content-desc'),'bounds':a.get('bounds')})
 rows.append({'xml':p.name,'nodes':nodes})
(d/'visible-cards.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
for row in rows:
 print(row['xml'])
 for x in row['nodes']:
  z=x['description'] or x['text']
  if '工具 c1_multi' in z:print(z[:500].replace('\n',' | '))
