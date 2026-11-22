import pathlib,xml.etree.ElementTree as E,json
out=pathlib.Path(__file__).parent/'phone-case-followup'
rows=[]
for p in sorted(out.glob('wait-*.xml')):
 root=E.parse(p)
 attrs=[]
 for n in root.iter('node'):
  a=n.attrib
  if a.get('content-desc') or a.get('text'):
   attrs.append({k:a.get(k,'') for k in ('text','content-desc','enabled','clickable')})
 rows.append({'file':p.name,'nodes':attrs})
(out/'wait-labels.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
for row in rows[-3:]:
 print(row['file'])
 for a in row['nodes']:print(a['text'] or a['content-desc'],a['enabled'],a['clickable'])
