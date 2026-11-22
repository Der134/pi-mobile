import json
from pathlib import Path
import tarfile

out=Path(__file__).resolve().parent
assets=json.loads((out/'lens-assets-candidate.json').read_text(encoding='utf-8'))
graph=json.loads((out/'lens-lock-graph.json').read_text(encoding='utf-8'))
rows=[]
for pkg in graph['packages']:
    if not pkg['present_in_fixed_archive'] or pkg['os'] is not None: continue
    prefix='package/npm/'+pkg['lock_path']+'/'
    files=[r for r in assets['files'] if r['path'].startswith(prefix) and any(r['path'].split('/')[-1].lower().startswith(n) for n in ('license','licence','copying','notice','copyright','thirdpartynotice'))]
    rows.append({'component':pkg['lock_path'],'version':pkg['version'],'source':pkg['resolved'],'npm_integrity':pkg['integrity'],'declared_license':pkg['license'],'candidate_texts':files,'scope':'paths and hashes are actual candidate archive entries; applicability and additional notices require review'})
for p in assets['lsp_sources']:
    prefix='package/tools/node_modules/'+p['name']+'/'
    files=[r for r in assets['files'] if r['path'].startswith(prefix) and any(r['path'].split('/')[-1].lower().startswith(n) for n in ('license','licence','copying','notice','copyright','thirdpartynotice'))]
    rows.append({'component':p['name'],'version':p['version'],'source':p['url'],'source_sha256':p['sha256'],'npm_integrity':p['integrity'],'declared_license':p['licenseDeclaration'],'candidate_texts':files,'scope':'bundled artifact may have additional source dependencies requiring separate notice audit'})
with tarfile.open(out/'lens-assets-candidate.tgz','r:gz') as t:
    lock=json.load(t.extractfile('package/npm/node_modules/pi-lens/scripts/grammars.lock.json'))
grammars=[]
for r in assets['files']:
    prefix='package/npm/node_modules/pi-lens/grammars/'
    if r['path'].startswith(prefix) and r['path'].endswith('.wasm'):
        name=r['path'].split('/')[-1]
        grammars.append({'path':r['path'],'sha256':r['sha256'],'lock_value':lock.get('grammars',{}).get(name),'origin_package':lock.get('package'),'origin_version':lock.get('version'),'license_text_and_exact_source':'UNKNOWN; match upstream grammar provenance and notice independently'})
result={'scope':'candidate asset mapping, not final APK distribution closure or legal review','archive_sha256':assets['archive_sha256'],'packages':rows,'grammar_wasm':grammars,'native_cli':{'sha256':'ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def','source_tag':'0.51.0','source_commit':'48b54b3120b70fa9e8cbb40a03bf3bfebe6bf50a','source_records':'../C2-R4/resume-20261105/source-info.json','workspace_text_candidates':'../lead/C2-R4-review/workspace-license-mapping.json','third_party_text_candidates':'../lead/C2-R4-review/upstream-notices.json','linked_closure':'UNKNOWN'},'node_runtime':'UNKNOWN: establish exact binary provenance, version and bundled notices from actual candidate APK'}
(out/'license-candidate-mapping.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print('package candidates',len(rows),'no located texts',sum(not r['candidate_texts'] for r in rows),'grammar files',len(grammars))
