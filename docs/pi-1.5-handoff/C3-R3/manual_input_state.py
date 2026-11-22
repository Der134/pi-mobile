import pathlib,xml.etree.ElementTree as E,json
d=pathlib.Path(__file__).parent/'phone-c1-manual'
files=sorted(d.glob('manual-input-*.xml'),key=lambda p:int(p.stem.split('-')[-1]))
if not files:print('no snapshots');raise SystemExit
root=E.parse(files[-1])
edits=[n.attrib.get('text','') for n in root.iter('node') if n.attrib.get('class')=='android.widget.EditText']
print(json.dumps({'latest':files[-1].name,'count':len(edits),'lengths':[len(x) for x in edits],'exact_probe':len(edits)==1 and edits[0].strip()=='C1_R2 success'}))
