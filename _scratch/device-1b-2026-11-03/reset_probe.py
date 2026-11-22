import importlib.util
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.argv = ['device.py', 'helpers-only']
spec = importlib.util.spec_from_file_location('device_helpers', here / 'device.py')
d = importlib.util.module_from_spec(spec)
try:
    spec.loader.exec_module(d)
except ValueError as error:
    assert str(error) == 'helpers-only'
d.focus()
for name in ['device-audit.jsonl', 'child-trace.jsonl']:
    (here / ('failure-' + name)).write_bytes(d.adb('exec-out', 'run-as', d.PKG, 'cat', 'files/' + name, binary=True))
(here / 'failure-marker.txt').write_text(d.adb('exec-out', 'run-as', d.PKG, 'cat', 'files/engine_active'), encoding='utf-8')
d.log('fixture-force-stop', package=d.PKG, reason='preserved failed cleanup; reset fixture for independent FGS inspection')
d.adb('shell', 'am', 'force-stop', d.PKG)
(here / 'after-fixture-reset-services.txt').write_text(d.adb('shell', 'dumpsys', 'activity', 'services', d.PKG), encoding='utf-8')
d.log('fixture-relaunch', output=d.adb('shell', 'am', 'start', '-n', d.PKG + '/com.pipocket.pipocket.MainActivity'))
