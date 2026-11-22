from pathlib import Path
import hashlib,json,re,tarfile,zipfile
from collections import Counter
OUT=Path(__file__).resolve().parent; BASE=OUT.parents[1]
def digest(b): return hashlib.sha256(b).hexdigest()
def readjson(p): return json.loads(p.read_text(encoding='utf-8-sig'))
inputs=[]
for rel in ['C1-R4/evidence/source-audit/model-field-guidance.json','C1-R4/archives/pi-official.tgz','C3-R3/final-ui/candidate-source.zip','C1-R5/CONSUMER-SOURCES.json']:
 p=BASE/rel; b=p.read_bytes(); item={'path':rel,'bytes':len(b),'sha256':digest(b)}
 if rel.startswith('C1-R4/'):
  recorded=next(x for x in readjson(BASE/'C1-R4/SHA256.json') if x['path']==rel.removeprefix('C1-R4/')); assert item['bytes']==recorded['bytes'] and item['sha256']==recorded['sha256'];item['matchesR4Manifest']=True
 inputs.append(item)
guidance=readjson(BASE/'C1-R4/evidence/source-audit/model-field-guidance.json'); assert len(guidance['missing'])==44
member='pi-f9a26365568127461c47a07a37dcb42c140a3ac5/packages/coding-agent/schemas/models.schema.json'
with tarfile.open(BASE/'C1-R4/archives/pi-official.tgz') as t: raw=t.extractfile(member).read()
schema=json.loads(raw); dest=OUT/'sources/official/models.schema.json';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
inputs.append({'path':dest.relative_to(OUT).as_posix(),'bytes':len(raw),'sha256':digest(raw),'archiveMember':member})
# Keep source positions for each schema node so duplicate property names cannot borrow another line.
text=raw.decode(); decoder=json.JSONDecoder(); locations={}
def whitespace(i):
 while i<len(text) and text[i].isspace(): i+=1
 return i
def parse(i,pointer=''):
 i=whitespace(i);locations[pointer]=text.count('\n',0,i)+1
 if text[i]=='{':
  i=whitespace(i+1)
  while text[i]!='}':
   key,end=decoder.raw_decode(text,i); i=whitespace(end);assert text[i]==':';i=parse(i+1,pointer+'/'+key.replace('~','~0').replace('/','~1'));i=whitespace(i)
   if text[i]==',':i=whitespace(i+1)
   else: assert text[i]=='}'
  return i+1
 if text[i]=='[':
  i=whitespace(i+1);n=0
  while text[i]!=']':
   i=parse(i,pointer+'/'+str(n));n+=1;i=whitespace(i)
   if text[i]==',':i=whitespace(i+1)
   else: assert text[i]==']'
  return i+1
 return decoder.raw_decode(text,i)[1]
parse(0)
def at(pointer):
 node=schema
 for key in pointer.lstrip('/').split('/'):
  key=key.replace('~1','/').replace('~0','~');node=node[int(key)] if isinstance(node,list) else node[key]
 return node
def constraints(n): return {k:v for k,v in n.items() if k not in ['description','$comment','properties','patternProperties','$defs']}
def walk(n,p=''):
 if isinstance(n,dict):
  yield p,n
  for k,v in n.items():yield from walk(v,p+'/'+k.replace('~','~0').replace('/','~1'))
 elif isinstance(n,list):
  for i,v in enumerate(n):yield from walk(v,p+'/'+str(i))
all_nodes=list(walk(schema));refs={}
for ptr,n in all_nodes:
 if '$ref' in n: refs.setdefault(n['$ref'],[]).append({'pointer':ptr,'line':locations[ptr],'description':n.get('description')})
consumer_sources=readjson(BASE/'C1-R5/CONSUMER-SOURCES.json'); app_sources=[r for r in consumer_sources if r['path'].startswith('consumers/')]
with zipfile.ZipFile(BASE/'C3-R3/final-ui/candidate-source.zip') as z:
 for r in app_sources:
  b=z.read(r['member']); assert digest(b)==r['sha256'] and b==(BASE/'C1-R5'/r['path']).read_bytes();inputs.append({**r,'matchesArchiveAndExtracted':True})
 names=[n for n in z.namelist() if n.endswith('.dart') and '/lib/' in '/'+n];pattern=r'models\.schema|settings\.schema|JsonEditor|json.?editor|JSON.?编辑|原始.?JSON|schema.?aware';hits=[]
 for n in names:
  for i,line in enumerate(z.read(n).decode('utf-8-sig').splitlines(),1):
   if re.search(pattern,line,re.I):hits.append({'member':n,'line':i,'text':line})
 scan={'classification':'FACT','archive':'C3-R3/final-ui/candidate-source.zip','membersScanned':len(names),'selector':'*.dart with /lib/ in member path','literalRegex':pattern,'hits':hits,'inferenceLimit':'zero literal matches do not prove every possible editor/consumer is absent; known provider/settings implementations are read separately'}
(OUT/'EDITOR-SCAN.json').write_text(json.dumps(scan,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
rows=[]
for i,missing in enumerate(guidance['missing'],1):
 ptr=missing['pointer'];node=at(ptr);assert node.get('description') is None
 category='schema_meta' if ptr=='/properties/$schema' else 'ref_location' if '$ref' in node else 'container' if node.get('type') in ['object','array'] else 'actual_scalar_or_union_field'
 ancestors=[];parts=ptr.split('/')
 for end in range(len(parts)-1,0,-1):
  parent='/'.join(parts[:end])
  try: obj=at(parent)
  except (KeyError,ValueError,TypeError):continue
  if isinstance(obj,dict) and obj.get('description'):ancestors.append({'pointer':parent,'line':locations[parent],'description':obj['description']})
 target=None
 if '$ref' in node:
  targetptr=node['$ref'][1:];targetnode=at(targetptr);target={'pointer':targetptr,'line':locations[targetptr],'description':targetnode.get('description'),'constraints':constraints(targetnode),'children':[{'name':k,'line':locations[targetptr+'/properties/'+k],'description':v.get('description'),'constraints':constraints(v)} for k,v in targetnode.get('properties',{}).items()]}
 inbound=[]
 if ptr.startswith('/$defs/'):
  defptr='/'+('/'.join(ptr.split('/')[1:3]));inbound=refs.get('#'+defptr,[])
 selfdescribing=any(k in node for k in ['type','enum','const','anyOf','oneOf']) or ('items' in node and any(k in node['items'] for k in ['type','enum','const']))
 constraints_text=json.dumps(constraints(node),ensure_ascii=False,separators=(',',':'))
 # Inspect consumer form scope, rather than equating property declarations with GUI fields.
 mobile={'classification':'FACT','knownFormsExposeDedicatedEditor':False,'knownForms':'provider credential form and fixed settings form in archived C3-R3 final-ui','sourceEvidence':['sources/app/lib/ui/providers_page.dart:261-290','sources/app/lib/ui/providers_page.dart:333-405','sources/app/lib/settings_manager.dart:320-361','sources/app/lib/settings_page.dart:764-841'],'note':'No dedicated editor for this schema path in the inspected forms; this is not a claim that no engine/extension/external consumer can use the field.'}
 if ptr=='/properties/providers':mobile['note']='Container is indirectly read/written by configuredProviders and _setProviderBaseUrl; the form exposes baseUrl, not an editor for the whole providers object.';mobile['indirectContainerMutation']=True
 else:mobile['indirectContainerMutation']=False
 rows.append({'index':i,'owner':'C4 (original consumer owner retained; C1 prepares source map)','classification':'FACT','pointer':ptr,'schemaLine':locations[ptr],'source':'sources/official/models.schema.json','primaryCategory':category,'directDescription':None,'constraints':constraints(node),'hasTypeEnumOrUnionHints':selfdescribing,'refTarget':target,'ancestorDescriptions':ancestors,'definitionUsageDescriptions':inbound,'actualMobileForm':mobile,'externalSchemaAwareEditor':{'classification':'UNKNOWN','missing':'actual editor name/version/schema association, exact fixture and hover/completion/validation evidence; ref-description fallback must be observed in that consumer','nextStep':'C4 runs the already existing intended editor with fixed schema and isolated sample; do not create an editor'},'disposition':{'classification':'INFERENCE','kind':'support boundary or unmeasured consumer; not an automatically confirmed App defect','basis':'schema declaration/constraints plus inspected fixed forms','falsifier':'C4 demonstrates an exposed existing control or an agreed schema-aware consumer missing an approved description/validation requirement'}})
counts=dict(Counter(r['primaryCategory'] for r in rows));summary={'classification':'FACT','rowCount':len(rows),'primaryCategoryCounts':counts,'refTargetsWithOwnDescription':sum(bool(r['refTarget'] and r['refTarget']['description']) for r in rows),'refLocations':sum(bool(r['refTarget']) for r in rows),'hasTypeEnumOrUnionHints':sum(r['hasTypeEnumOrUnionHints'] for r in rows),'dedicatedMobileEditorsObservedInInspectedForms':0,'indirectContainerMutationPaths':sum(r['actualMobileForm']['indirectContainerMutation'] for r in rows),'externalEditorObserved':False,'productChanges':0,'deviceActions':0,'newAppChecks':0}
result={'owner':'C4 retained for coding-agent-098/115','statusChangeApplied':False,'baseline':'C3-R3 final-ui archived source, not a claim about C3-R4 final frozen APK','sourceCommit':'f9a26365568127461c47a07a37dcb42c140a3ac5','scope':guidance['scope'],'summary':summary,'rows':rows}
(OUT/'FIELD-44.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(OUT/'FIELD-44-INPUTS-SHA256.json').write_text(json.dumps(inputs,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False))
