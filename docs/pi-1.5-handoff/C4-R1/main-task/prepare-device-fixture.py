"""Write only fake C4 configuration into a new host TEMP directory; no ADB."""
import hashlib, json, pathlib, sys, tempfile, time

device_agent, device_cwd = sys.argv[1:3]
root = pathlib.Path(tempfile.mkdtemp(prefix='pipocket-C4-device-fixture-'))
agent = root / 'agent'
(agent / 'powerline-footer').mkdir(parents=True)
settings = {'extensions':[device_agent.rstrip('/')+'/npm/node_modules/pi-powerline-footer/index.ts'],
            'packages':[], 'powerline':{'welcome':False,'workingVibes':{'enabled':False}},
            'probeC4Sentinel':{'keep':731}}
now = int(time.time()*1000)
queue = {'id':'probe-C4-queue','text':'probe-C4-queued-text','createdAt':now,'updatedAt':now,
         'source':{'cwd':device_cwd},'target':{'kind':'global'},'intent':'follow-up','status':'queued'}
files = {'settings.json':settings, 'powerline-footer/stash-history.json':{'version':1,'history':['probe-C4-stashed-text']}}
for name, data in files.items():
    (agent/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(agent/'powerline-footer/inbox.jsonl').write_text(json.dumps(queue)+'\n',encoding='utf-8')
manifest = {'scope':'fake config only, fresh isolated debug agent; never replace a user agent',
            'deviceAgent':device_agent,'deviceCwd':device_cwd,
            'files':{f.relative_to(root).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in root.rglob('*') if f.is_file()}}
(root/'SHA256.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(root)
