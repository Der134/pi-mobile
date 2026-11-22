import hashlib, io, json, pathlib, re, tarfile, time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SOURCE = ROOT/'docs/pi-1.5-handoff/C3/fixed-npm.tgz'
assert ROOT.name == 'pi-mobile'
EXPECTED = '44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5'
started = time.time()
def digest(path):
    value = hashlib.sha256()
    with path.open('rb') as f:
        while block := f.read(1024*1024): value.update(block)
    return value.hexdigest()
assert digest(SOURCE) == EXPECTED
manifests, inventory, imports, direct = {}, [], {}, {}
lock_bytes = None
with tarfile.open(SOURCE,'r|gz') as archive:
    for member in archive:
        if not member.isfile():
            if member.issym() or member.islnk(): inventory.append((member.name,member.size,'link'))
            continue
        name = member.name.removeprefix('./')
        inventory.append((name,member.size,'file'))
        if name == 'npm/package-lock.json': lock_bytes = archive.extractfile(member).read()
        elif name.endswith('/package.json'):
            data = archive.extractfile(member).read()
            try: manifests[name[len('npm/'):-len('/package.json')]] = (json.loads(data),data)
            except (ValueError,UnicodeDecodeError): pass
        elif name.startswith('npm/node_modules/pi-web-access/dist/') and name.endswith(('.js','.mjs','.cjs')):
            data = archive.extractfile(member).read()
            text = data.decode('utf-8')
            found = set(re.findall(r'''(?:\bfrom\s*|\bimport\s*\(|\brequire\s*\()\s*["']([^"']+)["']''',text))
            imports[name] = sorted(x for x in found if not x.startswith(('.', '/')))
            if name.endswith('/dist/index.js'): direct[name] = hashlib.sha256(data).hexdigest()
assert lock_bytes
lock = json.loads(lock_bytes)
packages = lock['packages']
actual = {loc:manifests[loc][0] for loc in packages if loc in manifests}
def resolve(loc, name):
    parts = loc.split('/')
    for i in range(len(parts),-1,-1):
        prefix = '/'.join(parts[:i])
        if prefix.endswith('node_modules'): continue
        candidate = (prefix+'/' if prefix else '')+'node_modules/'+name
        if candidate in actual: return candidate
    return None
pending = ['node_modules/pi-web-access']
selected, edges, missing, peers = set(), [], [], []
while pending:
    loc = pending.pop()
    if loc in selected: continue
    selected.add(loc)
    manifest = actual[loc]
    for kind in ['dependencies','optionalDependencies','peerDependencies']:
        for name, wanted in manifest.get(kind,{}).items():
            if kind == 'peerDependencies' and (name.startswith('@earendil-works/') or name == 'typebox'):
                peers.append({'from':loc,'name':name,'range':wanted,'providedBy':'fixed pi 1.5.0 extension loader alias; not bundled here'})
                continue
            found = resolve(loc,name)
            optional = kind == 'optionalDependencies' or (kind == 'peerDependencies' and manifest.get('peerDependenciesMeta',{}).get(name,{}).get('optional') is True)
            edge = {'from':loc,'kind':kind,'name':name,'wanted':wanted,'resolved':found,'optional':optional}
            edges.append(edge)
            if found: pending.append(found)
            else: missing.append(edge)
assert actual['node_modules/pi-web-access']['version'] == '0.46.0'
assert not [m for m in missing if not m['optional']], missing
locations = sorted(actual,key=len,reverse=True)
def owner(name):
    relative = name.removeprefix('npm/')
    return next((p for p in locations if relative == p or relative.startswith(p+'/')),None)
def wanted(name):
    loc = owner(name)
    if loc not in selected: return False
    if loc == 'node_modules/pi-web-access':
        rel = name[len('npm/'+loc+'/'):]
        return rel.startswith('dist/') or rel in ['package.json','LICENSE','LICENSE.md','LICENSE.txt','NOTICE','NOTICE.md']
    return True
links = [x for x in inventory if x[2]=='link' and wanted(x[0])]
assert not links, links
out = HERE/'probe-C4-web-runtime.tar'
files, native, total = {}, [], 0
with tarfile.open(SOURCE,'r|gz') as source, tarfile.open(out,'w',format=tarfile.PAX_FORMAT) as target:
    for member in source:
        name = member.name.removeprefix('./')
        if not member.isfile() or not wanted(name): continue
        data = source.extractfile(member).read()
        destination = 'pihome/'+name
        item = tarfile.TarInfo(destination)
        item.size = len(data)
        item.mode = member.mode
        item.mtime = 0
        target.addfile(item,io.BytesIO(data))
        files[destination] = {'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
        total += len(data)
        if re.search(r'\.(node|dll|exe|so|dylib)$',name,re.I): native.append(destination)
        if name.endswith('pi-web-access/dist/index.js'):
            (HERE/'fixed-index.js').write_bytes(data)
(HERE/'package-lock.json').write_bytes(lock_bytes)
(HERE/'pi-web-access.package.json').write_bytes(manifests['node_modules/pi-web-access'][1])
selected_records = {loc:{'name':actual[loc]['name'],'version':actual[loc]['version'],'packageJsonSha256':hashlib.sha256(manifests[loc][1]).hexdigest(),'lock':packages[loc]} for loc in sorted(selected)}
(HERE/'DEPENDENCY-GRAPH.json').write_text(json.dumps({'packages':selected_records,'edges':edges,'missingOptional':missing,'enginePeers':peers,'links':links},indent=2),encoding='utf-8')
(HERE/'BARE-IMPORTS.json').write_text(json.dumps({'scope':'literal from/import()/require() regex in fixed web dist .js/.mjs/.cjs; computed targets not proven','files':imports},indent=2),encoding='utf-8')
(HERE/'PAYLOAD-SHA256.json').write_text(json.dumps(files,indent=2),encoding='utf-8')
assert len(files)>1
with tarfile.open(out,'r:') as check:
    assert sorted(check.getnames()) == sorted(files)
    for item in check:
        data = check.extractfile(item).read()
        assert hashlib.sha256(data).hexdigest() == files[item.name]['sha256']
record = {'classification':'FACT','input':str(SOURCE.relative_to(ROOT)),'inputSha256':EXPECTED,'lockSha256':hashlib.sha256(lock_bytes).hexdigest(),'webVersion':'0.46.0','fixedIndexSha256':direct,'packageCount':len(selected),'members':len(files),'payloadBytes':total,'tarBytes':out.stat().st_size,'tarSha256':digest(out),'nativeBinaryFiles':native,'missingOptional':missing,'scope':'locked actual installed dependency graph; not Android load/runtime validation','startedAt':started,'endedAt':time.time()}
(HERE/'BUILD.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps(record,indent=2),flush=True)
