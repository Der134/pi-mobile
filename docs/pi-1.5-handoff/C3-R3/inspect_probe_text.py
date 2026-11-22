import pathlib,xml.etree.ElementTree as E
d=pathlib.Path(__file__).parent/'phone-c1-manual'
p=max(d.glob('manual-input-*.xml'),key=lambda x:int(x.stem.split('-')[-1]))
for n in E.parse(p).iter('node'):
 if n.attrib.get('class')=='android.widget.EditText':print(repr(n.attrib.get('text','')))
