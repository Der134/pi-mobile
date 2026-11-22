from pathlib import Path
import json,re,hashlib
out=Path(__file__).resolve().parent
project=out.parents[4]
source=out/'grammar-sources'
metadata=json.loads((source/'tree-sitter-wasms-0.1.13.metadata.json').read_text())
evidence=project/'docs/pi-1.5-handoff/C2-R5/grammar-upstream-evidence.json'
old=json.loads(evidence.read_text(encoding='utf8'))
work=Path(json.loads((out/'temporary-root.json').read_text())['root'])
grammars=work/'candidate/package/npm/node_modules/pi-lens/grammars'
lock=(source/'tree-sitter-wasms-pnpm-lock.yaml').read_text()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
overrides={r['grammar']:r for r in json.loads((out/'GRAMMAR-PROVENANCE.json').read_text())['results']}
rows=[]
for item in old['grammars']:
 name=item['grammar']
 if name in overrides:
  rows.append(overrides[name]);continue
 package='tree-sitter-typescript' if name=='tree-sitter-tsx.wasm' else name[:-5]
 version=re.search(r'^  '+re.escape(package)+r':\n    specifier:.*\n    version: ([^\n]+)',lock,re.M)[1]
 matches=item['candidate_sha256']==sha(grammars/name) and any(x['matches_candidate'] for x in item['upstream_matches'])
 assert matches,name
 rows.append({'grammar':name,'currentSha256':sha(grammars/name),'publishedPackage':'tree-sitter-wasms','publishedVersion':'0.1.13','priorArchiveEvidence':str(evidence),'priorArchiveEvidenceSha256':sha(evidence),'currentByteHashMatchesPriorPublishedMatch':matches,'lockedSourcePackage':package,'lockedSourceVersion':version,'underlyingSourceLicenseTexts':'UNKNOWN: official exact source archives currently TLS EOF; no complete notices claim'})
result={'scope':'12 grammar provenance mapping; no reproducible binary rebuild or legal approval. Base ten byte hash evidence is chained to archived C2-R5 evidence, not a new archive download.','baseGitHead':metadata['gitHead'],'baseBuildSha256':sha(source/'tree-sitter-wasms-build.ts'),'baseLockSha256':sha(source/'tree-sitter-wasms-pnpm-lock.yaml'),'grammars':rows}
(out/'GRAMMAR-MAP.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print('mapped',len(rows))
