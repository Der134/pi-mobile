import pathlib,xml.etree.ElementTree as E,json,sys
p=pathlib.Path(sys.argv[1]);root=E.parse(p)
for n in root.iter('node'):
 a=n.attrib
 if (a.get('content-desc') or a.get('text')) and (a.get('clickable')=='true' or '压缩' in a.get('content-desc','') or '重试' in a.get('content-desc','')):
  print(json.dumps({k:a.get(k,'') for k in ('text','content-desc','clickable','class','checked','bounds')},ensure_ascii=False))
