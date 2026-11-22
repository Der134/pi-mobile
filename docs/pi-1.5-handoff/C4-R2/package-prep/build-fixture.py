"""Build the bound C4 debug-only payload entirely inside this delivery directory."""
import hashlib
import io
import json
import pathlib
import tarfile
import time
import zipfile

here = pathlib.Path(__file__).resolve().parent
workspace = here.parents[3]
r1 = workspace / 'docs/pi-1.5-handoff/C4-R1/main-task'
archive = r1 / 'pi-powerline-footer-0.22.0-C4-rpc.zip'
expected_archive = 'dae9e07cd97c7ae37b74c6fd84f416aa1d6d8be2fc5ba1b3b2bc1fc3261c5ead'
expected_index = '006a9b6da807aac71443d00f8a7ba08b281fbc9363374301f8afe5883c7e8f51'
sha = lambda data: hashlib.sha256(data).hexdigest()
assert sha(archive.read_bytes()) == expected_archive
agent = '/data/user/0/com.pipocket.pipoc.debug/files/pihome'
cwd = '/data/user/0/com.pipocket.pipoc.debug/files'
input_path = here / 'FIXTURE-INPUT.json'
if not input_path.exists():
    input_path.write_text(json.dumps({'agent':agent,'cwd':cwd,'createdAt':int(time.time()*1000)},indent=2)+'\n',encoding='utf-8')
bound = json.loads(input_path.read_text(encoding='utf-8'))
assert bound['agent'] == agent and bound['cwd'] == cwd
settings = {'extensions':[agent+'/npm/node_modules/pi-powerline-footer/index.ts'],
            'packages':[],'powerline':{'welcome':False,'workingVibes':{'enabled':False}},
            'workingVibe':'off',
            'probeC4Sentinel':{'keep':731}}
queue = {'id':'probe-C4-queue','text':'probe-C4-queued-text','createdAt':bound['createdAt'],'updatedAt':bound['createdAt'],
         'source':{'cwd':cwd},'target':{'kind':'global'},'intent':'follow-up','status':'queued'}
json_bytes = lambda data: (json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
payload = {'pihome/settings.json':json_bytes(settings),
           'pihome/powerline-footer/stash-history.json':json_bytes({'version':1,'history':['probe-C4-stashed-text']}),
           'pihome/powerline-footer/inbox.jsonl':(json.dumps(queue)+'\n').encode('utf-8')}
package_manifest = {}
with zipfile.ZipFile(archive) as source:
    assert source.testzip() is None
    for name in source.namelist():
        relative = pathlib.PurePosixPath(name).relative_to('pi-powerline-footer')
        assert not relative.is_absolute() and '..' not in relative.parts
        data = source.read(name)
        include = relative.suffix == '.ts' or str(relative) == 'package.json'
        package_manifest[str(relative)] = {'sha256':sha(data),'bytes':len(data),'includedInRuntimeTar':include}
        if include:
            payload['pihome/npm/node_modules/pi-powerline-footer/'+str(relative)] = data
assert package_manifest['index.ts']['sha256'] == expected_index
assert json.loads(payload['pihome/npm/node_modules/pi-powerline-footer/package.json'])['version'] == '0.22.0'
for name, data in payload.items():
    output = here / 'payload' / name
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_bytes(data)
hashes = {name:{'sha256':sha(data),'bytes':len(data)} for name,data in sorted(payload.items())}
sum_bytes = ''.join(f"{item['sha256']}  {name}\n" for name,item in hashes.items()).encode('utf-8')
payload['probe-C4-SHA256SUMS'] = sum_bytes
(here/'payload/probe-C4-SHA256SUMS').write_bytes(sum_bytes)
tar_path = here/'probe-C4-powerline-debug.tar'
with tarfile.open(tar_path,'w',format=tarfile.USTAR_FORMAT) as target:
    for name,data in sorted(payload.items()):
        info = tarfile.TarInfo(name)
        info.size = len(data)
        info.mode = 0o644
        info.mtime = 0
        target.addfile(info,io.BytesIO(data))
with tarfile.open(tar_path,'r') as verify:
    members = verify.getmembers()
    assert set(member.name for member in members) == set(payload)
    for member in members:
        assert member.isfile() and not member.name.startswith('/') and '..' not in pathlib.PurePosixPath(member.name).parts
        assert verify.extractfile(member).read() == payload[member.name]
assert not any(pathlib.PurePosixPath(name).name in {'auth.json','models.json','mcp.json','engine_args.json'} for name in payload)
(here/'R1-PACKAGE-SHA256.json').write_text(json.dumps(package_manifest,indent=2)+'\n',encoding='utf-8')
(here/'PAYLOAD-SHA256.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf-8')
result = {'classification':'FACT','inputPackageSha256':expected_archive,'inputIndexSha256':expected_index,
          'r1GeneratorSha256':sha((r1/'prepare-device-fixture.py').read_bytes()),
          'builderSha256':sha(pathlib.Path(__file__).read_bytes()),'fixtureInputSha256':sha(input_path.read_bytes()),
          'agent':agent,'cwd':cwd,'tarFile':tar_path.name,'tarSha256':sha(tar_path.read_bytes()),
          'packageFilesAudited':len(package_manifest),'runtimePackageFiles':sum(item['includedInRuntimeTar'] for item in package_manifest.values()),
          'fakeConfigurationFiles':3,'tarMembers':len(payload),'tarVerified':True,'deviceExecuted':False,
          'note':'runtime tar omits upstream documentation, sample JSON and tsconfig; complete R1 package per-file hashes remain in R1-PACKAGE-SHA256.json'}
(here/'BUILD.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2))
