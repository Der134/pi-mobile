from pathlib import Path
import hashlib,json,tarfile,zipfile

out=Path(__file__).resolve().parent
hand=out.parents[2];source=hand/'C2-R5'
def h(p):
    digest=hashlib.sha256()
    with p.open('rb') as f:
        while b:=f.read(1024*1024):digest.update(b)
    return digest.hexdigest()
def save(n,x):(out/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
record=json.loads((source/'input-check.json').read_text())
inputs=[]
for row in record['inputs']:
    p=Path(row['path']);actual=h(p);assert actual==row['sha256'] and p.stat().st_size==row['bytes']
    inputs.append({'path':row['path'],'bytes':row['bytes'],'sha256':actual,'match':True})
native=record['historical_apk'];p=Path(native['path']);assert h(p)==native['sha256']
with zipfile.ZipFile(p) as z:
    assert z.testzip() is None
    entry=z.read(native['entry']);assert hashlib.sha256(entry).hexdigest()==native['entry_sha256']
save('external-input-check.json',{'inputs':inputs,'historicalApkMatch':True,'historicalApkNativeEntryMatch':True,'scope':'existing artifacts only, no rebuilding or device invocation'})
candidate=json.loads((source/'lens-assets-candidate.json').read_text())
files={r['path']:r for r in candidate['files']}
mapdata=json.loads((source/'license-candidate-mapping.json').read_text())
texts=[]
for component in mapdata['packages']:
    for row in component['candidate_texts']:
        assert row['path'] in files and files[row['path']]['sha256']==row['sha256'] and files[row['path']]['bytes']==row['bytes']
    texts.append({'component':component['component'],'version':component['version'],'locatedTextCount':len(component['candidate_texts'])})
elf=[];packages=[]
with tarfile.open(source/'lens-assets-candidate.tgz') as t:
    for m in t:
        if not m.isfile():continue
        b=t.extractfile(m).read()
        if b[:4]==b'\x7fELF':elf.append(m.name)
        if m.name in ['package/tools/node_modules/typescript/package.json','package/tools/node_modules/typescript-language-server/package.json']:
            data=json.loads(b);packages.append({'path':m.name,'name':data['name'],'version':data['version'],'bin':data['bin'],'declaredDependencies':data.get('dependencies',{})})
binpaths=[n for n in files if '/tools/node_modules/.bin/' in n]
alias=[source/'device-lsp-events.jsonl',source/'lsp-recovery-events.jsonl']
assert h(alias[0])==h(alias[1])
grammar=json.loads((source/'grammar-upstream-evidence.json').read_text())
matches=[r['grammar'] for r in grammar['grammars'] if any(m['matches_candidate'] for m in r['upstream_matches'])]
differences=[r['grammar'] for r in grammar['grammars'] if not any(m['matches_candidate'] for m in r['upstream_matches'])]
save('integration-details.json',{'elfMembers':elf,'managedBinEntrypoints':binpaths,'languagePackages':packages,'allLicenseCandidateTextsMatchArchive':True,'componentTexts':texts,'lspEvidenceAliasesByteEqual':True,'lspAliasSha256':h(alias[0]),'grammarByteMatches':matches,'grammarByteDifferences':differences,'scope':'archive bytes and declarations; not legal applicability or complete runtime closure'})
print(json.dumps({'externalInputs':len(inputs),'ELF':len(elf),'managedBinFiles':len(binpaths),'licensePackages':len(texts),'missingTextComponents':[r['component'] for r in texts if not r['locatedTextCount']],'matchingGrammars':len(matches),'differentGrammars':differences}))
