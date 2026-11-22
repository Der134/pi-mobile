import pathlib,json,re,html
r=pathlib.Path(__file__).parent
for name in ['session','1000']:
 d=r/'evidence/browser-v3';text=(d/(name+'.dom.html')).read_text(encoding='utf8');m=re.search(r'<pre id="r4-observed"[^>]*>(.*?)</pre>',text,re.S);assert m;data=json.loads(html.unescape(m[1]));assert not data['errors'];assert data['systems']>=5;assert data['strong'][0]['weight']=='700';assert data['em'][0]['style']=='italic';record=json.loads((d/(name+'.json')).read_text());record['observed']=data;(d/(name+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8');print(name,data['entries'],len(data['strong']),data['errors'])
