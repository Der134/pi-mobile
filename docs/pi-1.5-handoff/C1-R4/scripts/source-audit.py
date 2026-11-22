import pathlib,json,hashlib
r=pathlib.Path(__file__).parent;o=r/'official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5';engine=r/'repro/engine150/pi-apk';out=r/'evidence/source-audit';out.mkdir();lock=json.loads((o/'package-lock.json').read_text());gondolin=json.loads((o/'packages/coding-agent/examples/extensions/gondolin/package.json').read_text());undici=json.loads((engine/'node_modules/undici/package.json').read_text());assert undici['version']=='8.12.3';assert gondolin['dependencies']['@earendil-works/gondolin']=='0.14.0';assert lock['packages']['node_modules/@earendil-works/gondolin']['version']=='0.14.0';(out/'versions.json').write_text(json.dumps({'undici':undici,'gondolin':gondolin,'lockGondolin':lock['packages']['node_modules/@earendil-works/gondolin']},indent=2));examples=o/'packages/coding-agent/examples/extensions';assert not(examples/'sandbox').exists();readme=(examples/'README.md').read_text();assert 'gondolin/' in readme;(out/'sandbox.json').write_text(json.dumps({'sandboxDirectoryExists':False,'replacementReadme':readme,'source':str(examples),'appDirectReferences':[]},indent=2));
schema=json.loads((o/'packages/coding-agent/schemas/models.schema.json').read_text());rows=[]
def visit(v,p):
 if isinstance(v,dict):
  for name,field in v.get('properties',{}).items():
   desc=field.get('description');ref=field.get('$ref');target=field
   if ref and ref.startswith('#/'):
    target=schema
    for part in ref[2:].split('/'):target=target[part]
    desc=desc or target.get('description')
   rows.append({'pointer':p+'/properties/'+name,'description':desc,'ref':ref,'type':field.get('type')})
  for k,x in v.items():visit(x,p+'/'+k)
 elif isinstance(v,list):
  for i,x in enumerate(v):visit(x,p+'/'+str(i))
visit(schema,'');(out/'model-field-guidance.json').write_text(json.dumps({'scope':'all declared property fields in models schema including containers, definitions, array items, ref targets; custom additionalProperties has no declared names','fields':rows,'missing':[x for x in rows if not x['description']]},ensure_ascii=False,indent=2));print('undici/gondolin exact, sandbox removed, schema fields',len(rows),'missing',len([x for x in rows if not x['description']]))
