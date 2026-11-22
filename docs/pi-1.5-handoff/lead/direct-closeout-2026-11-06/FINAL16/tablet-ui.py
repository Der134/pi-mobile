from pathlib import Path
import json
import sys

out = Path(__file__).resolve().parent
tools = out.parent / 'DS3/candidate/tools'
sys.path.insert(0, str(tools))
from ds3r1.device import Device
cfg_path = out/'tablet/device-config.json'
if not cfg_path.exists():
    cfg = json.loads((tools.parent/'device-config.sample.json').read_text())
    cfg.update(device='tablet',deviceSerial='02888C1205441540',package='com.pipocket.pipoc.lead.debug',apkSha256=json.loads((out/'APK.json').read_text())['sha256'],screenshotSizes=[[3200,2136],[2136,3200]],evidenceRoot=str(out/'tablet/manual'),gateStateRoot=str(out/'tablet/manual-state'),fixtureRequestLog=str(out/'tablet/server/requests.jsonl'))
    cfg_path.write_text(json.dumps(cfg,indent=2),encoding='utf8')
cfg=json.loads(cfg_path.read_text())
d=Device(cfg)
action=sys.argv[1]
tag='-'.join(sys.argv[1:])
if action=='nav': result=d.tap_nav(tag,sys.argv[2])
elif action=='engine': result=d.tap_engine_action(tag,sys.argv[2])
elif action=='snapshot':
    s=d.snapshot(tag)
    result={'page':s.page(),'texts':s.all_texts,'descriptions':list(s.message_descs),'buttons':list(s.buttons),'composer':s.composer_text}
elif action=='state': result=d.probe_current_state(tag)
elif action=='recover':
    p=d.prepare(tag,recovery=True)
    result={'nodes':len(p.nodes),'prepareId':p.prepare_id}
else: raise ValueError(action)
(out/'tablet'/('ui-'+tag+'.json')).write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
print(json.dumps(result,ensure_ascii=False))
