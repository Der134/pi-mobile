import importlib.util
from pathlib import Path

base = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
spec = importlib.util.spec_from_file_location('device_prepare', base / 'matrix/tools/device_prepare_v2.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.EXTENSIONS['heartbeat'] = (base / 'heartbeat-diagnostic/heartbeat.ts', '9eca04df1b03ea1358ab4118a96723401f65b068f3288c8fe733942e7cd5e2e2')
module.EXTENSIONS['heartbeat-v2'] = (base / 'heartbeat-diagnostic/heartbeat-v2.ts', 'ef07ef863f60e317d58c246df73943d2bfbe8128a37831ff1e9b4dd3d643ed86')
module.main()
