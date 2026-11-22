from pathlib import Path
import hashlib, json, os, subprocess, tarfile, tempfile, zipfile

out = Path(__file__).resolve().parent
root = out.parents[2]
source = root / 'C2-R5'
sha = lambda b: hashlib.sha256(b).hexdigest()
def hash_file(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        while data:=f.read(1024*1024): h.update(data)
    return h.hexdigest()
def save(name,value):
    (out/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf8')

expected=json.loads((source/'SHA256.json').read_text())['files']
actual={p.relative_to(source).as_posix():{'bytes':p.stat().st_size,'sha256':hash_file(p)} for p in source.rglob('*') if p.is_file() and p!=source/'SHA256.json'}
manifest={'expected':len(expected),'actual':len(actual),'missing':sorted(set(expected)-set(actual)),'extra':sorted(set(actual)-set(expected)),'changed':[k for k in expected.keys()&actual.keys() if expected[k]!=actual[k]]}
save('manifest-check.json',manifest)
assert not any(manifest[k] for k in ['missing','extra','changed'])

candidate=json.loads((source/'lens-assets-candidate.json').read_text())
assert hash_file(source/'lens-assets-candidate.tgz')==candidate['archive_sha256']
archive_files={}
with tarfile.open(source/'lens-assets-candidate.tgz') as archive:
    for item in archive:
        assert item.isfile() and not Path(item.name).is_absolute() and '..' not in Path(item.name).parts
        data=archive.extractfile(item).read();archive_files[item.name]={'bytes':len(data),'sha256':sha(data)}
        if item.name.endswith('/pi-lens/dist/index.js'): final_lens=data
assert len(archive_files)==len(candidate['files'])==1674
assert all(archive_files[r['path']]=={'bytes':r['bytes'],'sha256':r['sha256']} for r in candidate['files'])
draft_manifest=json.loads((source/'handoff-20261105/lens-assets-manifest.json').read_text())
stripped={name.removeprefix('package/'):r['sha256'] for name,r in archive_files.items()}
assert draft_manifest['archiveSha256']==candidate['archive_sha256'] and draft_manifest['files']==stripped
save('archive-check.json',{'archiveSha256':candidate['archive_sha256'],'bytes':(source/'lens-assets-candidate.tgz').stat().st_size,'members':len(archive_files),'allMemberHashesMatch':True,'draftManifestPathsMatch':True,'nativeCliBundled':False,'finalLensIndexSha256':sha(final_lens)})

work=Path(tempfile.mkdtemp(prefix='pipocket-c2-accept-review-'))
save('temporary-root.json',{'root':str(work),'scope':'new isolated patch checks only; no devices, no C2 source writes'})
original=root/'C3/fixed-npm.tgz'
assert hash_file(original)==candidate['fixed_npm_sha256']
with tarfile.open(original) as archive:
    item=next(m for m in archive if m.isfile() and m.name.endswith('/pi-lens/dist/index.js'))
    original_lens=archive.extractfile(item).read()
lens=work/'lens/dist/index.js';lens.parent.mkdir(parents=True);lens.write_bytes(original_lens)
commands=[]
for patch in candidate['patches']:
    p=Path(patch['path']);assert hash_file(p)==patch['sha256']
    for flags in [['--check'],[]]:
        args=['git','-c','core.autocrlf=false','apply',*flags,str(p)]
        r=subprocess.run(args,cwd=work/'lens',capture_output=True)
        commands.append({'patch':p.name,'argv':args,'exit':r.returncode,'stderr':r.stderr.decode('utf8',errors='replace')})
        assert r.returncode==0,commands[-1]
assert lens.read_bytes()==final_lens
args=['D:/Programs/nodejs/node.exe','--check',str(lens)]
r=subprocess.run(args,capture_output=True);commands.append({'argv':args,'exit':r.returncode,'stderr':r.stderr.decode('utf8',errors='replace')});assert r.returncode==0
save('patch-chain-check.json',{'originalLensSha256':sha(original_lens),'patches':candidate['patches'],'commands':commands,'finalMatchesCandidateBytes':True,'scope':'syntax and byte applicability only; not Android functional acceptance'})

c3=root/'C3-R4/final-v2/candidate-source.zip'
assert hash_file(c3)=='9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
dest=work/'app-draft'
before={}
with zipfile.ZipFile(c3) as z:
    assert z.testzip() is None
    for name in ['app/lib/engine_asset_transaction.dart','app/pubspec.yaml','app/pubspec.lock']:
        b=z.read(name);p=dest/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);before[name]=sha(b)
    assert sha(z.read('app/assets/engine/pi.tgz'))=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
    assert json.loads(z.read('app/assets/engine/engine_manifest.json'))=={'assetVersion':13,'piVersion':'1.5.0'}
patch=source/'handoff-20261105/lens-assets-draft.patch'
draft_commands=[]
for flags in [['--check'],[]]:
    args=['git','-c','core.autocrlf=false','apply','--ignore-space-change',*flags,str(patch)]
    r=subprocess.run(args,cwd=dest,capture_output=True)
    draft_commands.append({'argv':args,'exit':r.returncode,'stderr':r.stderr.decode('utf8',errors='replace')});assert r.returncode==0
after={p.relative_to(dest).as_posix():sha(p.read_bytes()) for p in dest.rglob('*') if p.is_file()}
save('draft-check.json',{'c3SourceSha256':hash_file(c3),'assetVersion':13,'piVersion':'1.5.0','patchSha256':hash_file(patch),'before':before,'after':after,'commands':draft_commands,'newCryptoPackageVersion':False,'cryptoDependencyPromotedToDirect':True,'startupConnected':False,'scope':'patch applicability only; worker host test and partial analyze reused separately'})

rows=[json.loads(s) for s in (source/'device-lsp-events.jsonl').read_text().splitlines()]
events=[r for r in rows if r['type']=='tool_result']
def event(phase,name):
    matches=[r['data'] for r in events if r['data']['phase']==phase and r['data']['event']['toolName']==name]
    assert len(matches)==1
    return matches[0]
cold=event(0,'lens_diagnostics');warm=event(1,'lens_diagnostics');defer=event(2,'lens_diagnostic_mark');suppress=event(3,'lens_diagnostic_mark');refresh=event(4,'lens_diagnostics')
identity=next(r['data'] for r in rows if r['type']=='identity')
restored=next(r['data'] for r in rows if r['type']=='fixture-restored')
initial=restored['initial'].encode();expected_sha=sha(initial)
suppressed=restored['initial'].replace('const answer: string = 42;','// pi-lens-ignore: 2322\nconst answer: string = 42;')
checks={
 'trusted_isolated_project':rows[0]['data']['trusted'] is True and rows[0]['data']['cwd'].endswith('/c2r5-probe'),
 'cold_unconfirmed':cold['event']['details']['lspFilesConfirmed']==0 and cold['event']['details']['lspFilesUnconfirmed']==1,
 'warm_confirmed_ts2322':warm['event']['details']['lspFilesConfirmed']>0 and '[typescript:2322]' in warm['event']['content'][0]['text'],
 'identity_from_report':identity['header'].startswith(identity['identity']['path']+' ') and '[typescript:2322]' in identity['line'],
 'defer_exact_identity':all(defer['event']['input'].get(k)==v for k,v in identity['identity'].items()) and defer['event']['input']['disposition']=='defer' and defer['event']['isError'] is False,
 'defer_no_file_change':defer['sampleSha256']==expected_sha,
 'suppress_exact_identity':all(suppress['event']['input'].get(k)==v for k,v in identity['identity'].items()) and suppress['event']['input']['disposition']=='suppress' and suppress['event']['isError'] is False,
 'suppress_file_contents':suppress['sample']==suppressed and suppress['sampleSha256']==sha(suppressed.encode()),
 'restored_exact_bytes':restored['restoredSha256']==expected_sha and restored['expectedSha256']==expected_sha,
 'refresh_blocking_still_visible':'[typescript:2322]' in refresh['event']['content'][0]['text'] and '(pending)' in refresh['event']['content'][0]['text'],
 'auxiliary_not_complete':warm['event']['details']['lspFilesPartiallyCovered']>0 and bool(warm['event']['details']['unconfirmedLspServerIds']),
}
assert checks==json.loads((source/'lsp-event-checks.json').read_text()) and all(checks.values())
save('lsp-checks-recomputed.json',{'checks':checks,'allMatchWorker':True,'inputSha256':hash_file(source/'device-lsp-events.jsonl'),'rawRpcFramesPresent':False,'scope':'recomputed existing isolated tool-result evidence; no new LSP/device invocation'})

grammar=json.loads((source/'grammar-upstream-evidence.json').read_text())
mapping=json.loads((source/'license-candidate-mapping.json').read_text())
save('scope-summary.json',{'candidatePackages':len(mapping['packages']),'candidateGrammars':len(mapping['grammar_wasm']),'candidateArchiveSha256':mapping['archive_sha256'],'candidateArchiveMatches':mapping['archive_sha256']==candidate['archive_sha256'],'grammarComparison':grammar['grammars'],'scope':mapping['scope'],'nodeRuntime':mapping['node_runtime'],'toolRows':13,'freshDeviceInvocations':0,'freshModelInvocations':0,'freshAppBuilds':0,'sharedProductWrites':0,'temporaryRoot':str(work)})
print(json.dumps({'manifest':manifest,'archiveFiles':len(archive_files),'patchChainMatches':True,'draftApplicable':True,'lspChecks':len(checks),'temp':str(work)}))
