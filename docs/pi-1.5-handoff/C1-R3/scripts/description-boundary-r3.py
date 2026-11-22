from run import *
s=json.loads((OUT/'reference-r3/schemas/models.schema.json').read_text())
p=s['properties']['providers']['patternProperties']['^.*$']['properties']
m=p['models']['items']['properties']
save('reference-r3/description-boundary.json',{'providerDirectDescription':{k:bool(v.get('description')) for k,v in p.items()},'modelDirectDescription':{k:bool(v.get('description')) for k,v in m.items()},'assertion':'Original overbroad all provider/model fields have a direct description is false; do not turn this into a new requirement'})
assert all(v.get('description') for v in p.values()),'not all provider fields have a direct description (container fields included)'
