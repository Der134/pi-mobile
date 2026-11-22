"""Isolated counterexample to the existing acceptance predicate; no device access."""
import sys
from pathlib import Path
import importlib.util
from types import SimpleNamespace

root = Path('F:/workspace/pi-mobile')
sys.path.insert(0, str(root / 'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS3/candidate/tools'))
source = root / 'docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16/device-scripts/ADDITIONS/tools/ds3r1/lifecycle_extra.py'
spec = importlib.util.spec_from_file_location('ds3r1.lifecycle_extra', source)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
from ds3r1.layout import Card
cards = [Card(x, 'interrupt', None, None, 'partial', 'fake-' + x) for x in 'ABC']
snap = SimpleNamespace(cards=cards, stop_visible=False, find_assistant_final=lambda text: False)
case = mod.CaseC.__new__(mod.CaseC)
case.device = SimpleNamespace(snapshot=lambda tag: snap)
case.run_state = {'sends': {'interrupt': {'baselineCardHashes': []}}, 'disconnectFixture': {'deliberateDisconnect': True}}
case._bind = lambda *a: {'error': 'no bound session'}
case._save = lambda: None
verdict = case.c_accept()
print('verdict:', verdict['verdict'], 'running_without_image:',
      sum(c.terminal is None and not c.has_image for c in cards),
      'session_error:', case.run_state['verdicts']['interrupt']['sessionBinding']['error'])
if verdict['verdict'] != 'PASS':
    raise SystemExit('Expected original defect was not reproduced')
