from pathlib import Path
import json, os, sys, tempfile

out = Path(__file__).resolve().parent
work = Path(json.loads((out / 'WORK.json').read_text(encoding='utf8'))['root'])
sys.path.insert(0, str(work / 'delivery/tools'))
from ds3r1.negatives import make_config, make_device, send_taps
from ds3r1.fakeworld import FakeWorld
import ds3r1.transport as transport_module

def forbidden(*args, **kwargs):
    raise AssertionError('real subprocess forbidden in no-device proof')
transport_module.subprocess.run = forbidden
case = Path(tempfile.mkdtemp(prefix='first-send-', dir=work / 'tests-temp'))
cfg = make_config(str(case))
world = FakeWorld(cfg, model='unapproved-synthetic-model', chip_provider=cfg['fakeProvider'])
device, transport = make_device(cfg, world)
device.preflight('first-send')
device.type_text('first-send-type', cfg['promptSuccess'])
error = None
try:
    device.send('first-send', cfg['promptSuccess'], 'success', 'first-send')
except Exception as exc:
    error = type(exc).__name__ + ': ' + str(exc)
result = {'scope': 'Actual sealed R2 Device, explicit fake transport; no device/model request', 'visibleProvider': cfg['fakeProvider'], 'expectedModel': cfg['fakeModel'], 'actualSyntheticModel': world.model, 'modelRequestsIssued': len(world.sends), 'sendTaps': len(send_taps(transport)), 'errorOnlyAfterSend': error, 'sessionFileEnumerationCommands': sum('find files/pihome/sessions' in ' '.join(c) for c in transport.calls)}
(out / 'FIRST-SEND-RED.json').write_text(json.dumps(result, indent=2), encoding='utf8')
assert result['modelRequestsIssued'] == 1 and result['sendTaps'] == 1
print(json.dumps(result))
