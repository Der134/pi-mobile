import pathlib,xml.etree.ElementTree as E
p=pathlib.Path(__file__).parent/'tablet-install-confirmed'/'before-confirm.xml'
root=E.parse(p)
for n in root.iter('node'):
 a=n.attrib
 if a.get('text'):print(a['text'],a.get('resource-id'),a.get('enabled'))
