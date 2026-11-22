import pathlib,xml.etree.ElementTree as E,json
d=pathlib.Path(__file__).parent/'phone-c1-trace-abort'
rows=[]
for p in sorted(list(d.glob('before-abort.xml'))+list(d.glob('abort-review-*.xml'))):
 nodes=[]
 for n in E.parse(p).iter('node'):
  a=n.attrib; v=(a.get('text','')+' '+a.get('content-desc','')).strip()
  if any(x in v for x in ('c1_multi','partial-','图片','C1 abort','失败','取消','停止生成')):
   nodes.append({'text':a.get('text'),'description':a.get('content-desc'),'bounds':a.get('bounds')})
 rows.append({'xml':p.name,'nodes':nodes})
(d/'visible-cards.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
for r in rows:
 print(r['xml'])
 for n in r['nodes']:print((n['description'] or n['text']).replace('\n',' | ')[:600])
