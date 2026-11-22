from pathlib import Path
import hashlib
import json
import zipfile

out = Path(__file__).resolve().parent
meta = json.loads((out / 'TEMP.json').read_text())
engine = Path(meta['engine'])
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
before = {p:h for p,h in json.loads((out / 'INPUTS.json').read_text())['runtimeFilesBefore'].items() if p.startswith('dist/bundle/')}
after = {str(p.relative_to(engine)).replace('\\','/'):sha(p) for p in sorted((engine/'dist/bundle').rglob('*')) if p.is_file()}
assert len(after)==82
green=json.loads((out/'CLI-green.json').read_text())
schema_green=json.loads((out/'SCHEMA-MAIN-CLI.json').read_text())
schema_red=json.loads((out/'SCHEMA-MAIN-CLI-red.json').read_text())
assert green['allPass'] and schema_green['allPass']
archive=out/'bundle-runtime.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for relative in after:
        entry=zipfile.ZipInfo(relative,(2026,11,6,0,0,0))
        entry.compress_type=zipfile.ZIP_DEFLATED
        entry.external_attr=(0o100755 if relative.endswith(('/cli.js','/rpc-entry.js')) else 0o100644)<<16
        z.writestr(entry,(engine/relative).read_bytes())
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert {m.filename:hashlib.sha256(z.read(m)).hexdigest() for m in z.infolist()}==after
build=json.loads((out/'BUILD.json').read_text())
assert all(sha(Path(item['source']))==item['afterSha256'] for item in build['overlayModules'])
for name,h in build['effectiveInputs'].items():
    assert sha(engine/name)==h,name
changed=[{'path':p,'beforeSha256':before.get(p),'afterSha256':after.get(p)} for p in sorted(before.keys()|after.keys()) if before.get(p)!=after.get(p)]
schema_provenance=engine/'node_modules/@earendil-works/pi-schema/pipocket-patch.json'
manifest={
    'bundleArchive':{'path':archive.name,'bytes':archive.stat().st_size,'sha256':sha(archive)},
    'beforeBundleFiles':before,'afterBundleFiles':after,'changes':changed,
    'instructions':'Final tar replaces the entire old dist/bundle member set with this exact 82-member set. Do not append old chunks. This archive contains only dist/bundle files; no manifests, auth/config/user data or node_modules.',
    'buildInputModules':build['overlayModules'],'buildInputManifestSha256':sha(out/'BUILD.json'),
    'allEffectiveInputsVerified':True,'schemaProvenanceSha256':sha(schema_provenance),
    'schemaMainCliBeforeFailedCases':[{'i':x['i'],'name':x['name'],'expectedValid':x['valid'],'actualError':x['toolEnd']['isError'] if x['toolEnd'] else None} for x in schema_red['cases'] if not x['passed']],
    'schemaMainCliAfterAll11Pass':schema_green['allPass'],
    'localCliLockAndRouteAll4Pass':green['allPass'],
    'androidLensScope':'UNKNOWN: host is Windows. Android-only process.platform branch is not faked. Metafile includes exact package-manager.js input with PIPOCKET_LENS_PACKAGE_ROOT; final Android device run must prove pi-lens sourceInfo.path equals managed pi-lens 4.4.8 root and no install attempt.',
}
(out/'BUNDLE-DELIVERY.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
print(json.dumps({'archive':str(archive),'sha256':manifest['bundleArchive']['sha256'],'bytes':archive.stat().st_size,'files':len(after),'changedPaths':len(changed),'schemaBeforeFailedCases':manifest['schemaMainCliBeforeFailedCases']}))
