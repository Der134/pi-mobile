import pathlib,json
out=pathlib.Path(__file__).parent
v={}
for prefix in ('root','app'):
 head=(out/(prefix+'-head.stdout')).read_text(encoding='utf8').strip()
 lines=(out/(prefix+'-status.stdout')).read_text(encoding='utf8',errors='replace').splitlines()
 v[prefix]={'head':head,'tracked_changes':sum(not x.startswith('??') for x in lines),'untracked_entries':sum(x.startswith('??') for x in lines)}
(out/'repositories.json').write_text(json.dumps(v,indent=2),encoding='utf8')
print(json.dumps(v))
