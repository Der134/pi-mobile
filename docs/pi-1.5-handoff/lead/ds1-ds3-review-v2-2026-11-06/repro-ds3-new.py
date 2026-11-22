"""Reproduce original predicate defects through real methods and mocked device I/O.
No device transport, user data, or file writes; PASS means a reproduced defect.
"""
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
root = Path('F:/workspace/pi-mobile')
base = root / 'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS3/candidate/tools'
add = root / 'docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16/device-scripts/ADDITIONS/tools/ds3r1'
sys.path.insert(0, str(base))
spec = importlib.util.spec_from_file_location('ds3r1.lifecycle_extra', add / 'lifecycle_extra.py')
extra = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = extra
spec.loader.exec_module(extra)
from ds3r1.device import Device, GateBlocked
from ds3r1.expectations import verify_round
from ds3r1 import layout as L

def emit(test, **detail):
    print(json.dumps({'test': test, **detail}, ensure_ascii=False, sort_keys=True))

cfg = {'deviceSerial': 'serial', 'package': 'own.debug', 'apkSha256': 'a' * 64,
       'fakeProvider': 'probe-faux', 'fakeModel': 'model'}
nodes = [{'class': 'android.widget.EditText', 'text': 'C1R2 success'},
         {'class': 'android.widget.Button', 'content-desc': L.SEND_BUTTON, 'interactions': ['CLICKABLE']},
         {'class': 'android.widget.Button', 'content-desc': 'probe-faux', 'interactions': ['CLICKABLE']}]
prep = SimpleNamespace(prepare_id='prep', nonce='nonce', nodes=nodes, payload_sha='b' * 64, raw_len=100)
snap = L.Snapshot('prep', 'nonce', nodes, 'b' * 64, 100)
for cls, method in [(extra.CaseD, 'd_new_round'), (extra.CaseE, 'e_round_two')]:
    used = {'TAG-success': {'firstRound': 'already recorded'}}
    dev = object.__new__(Device)
    dev.cfg, dev.serial, dev.package = cfg, 'serial', 'own.debug'
    dev.installed_apk_verified, dev._last_prepare = 'a' * 64, prep
    dev.expected_provider_labels = ['probe-faux', 'probe-faux ' + chr(183) + ' model']
    dev.state = SimpleNamespace(last_command=lambda: None, load_sends=lambda: used)
    dev._latch_blockers = dev._unfinished_session_blockers = lambda: []
    dev._adb = lambda *a, **k: SimpleNamespace(text=lambda: 'package:/data/app/own.debug/base.apk')
    dev.prepare = lambda *a, **k: prep
    dev.snapshot = lambda *a: snap
    dev.tap_composer = dev.clear_composer = dev.type_text = lambda *a: None
    def forbidden_probe(*a, **k):
        raise AssertionError('Duplicate must be blocked before the local probe')
    dev.probe_current_state = forbidden_probe
    case = object.__new__(cls)
    case.tag, case.cfg, case.device = 'TAG', cfg, dev
    case.fixture = SimpleNamespace(baseline=lambda: 0)
    case.run_state = {'session': {}, 'sends': {'success': {'caseId': 'TAG-success'}}}
    try:
        getattr(case, method)()
    except GateBlocked as error:
        assert error.reasons == ["case-id 'TAG-success' already used"], error.reasons
        emit(cls.__name__ + '-duplicate-case-id', observed='BLOCKED', reasons=error.reasons)
    else:
        raise AssertionError('Expected duplicate case-id defect not reproduced')

def card(label, generation, output=None):
    return L.Card(label, 'success', 'success', 1,
                  output or 'FINAL-' + label + ' [Image: original 1x1]', generation + '-' + label)
def snapshot(cards):
    return SimpleNamespace(cards=cards, stop_visible=False, find_assistant_final=lambda text: [text],
                           card_hashes=lambda: {c.sha for c in cards})
def binding(prefix, wrong=False):
    return {'toolCalls': [{'id': prefix + x, 'name': 'wrong_tool' if wrong else 'c1_multi',
                          'arguments': {'label': 'WRONG' if wrong else x,
                                        'mode': 'error' if wrong else 'success'}} for x in 'ABC'],
            'assistantTexts': ['C1 final success']}

old = [card(x, 'old') for x in 'ABC']
verdict = verify_round('success', snapshot(old), [], binding('unrelated-', wrong=True))
assert verdict.ok, verdict.to_dict()
emit('wrong-tool-name-and-arguments', observed=verdict.status, reasons=verdict.reasons)
foreign = [card(x, 'foreign', 'FINAL-A FINAL-B FINAL-C [Image: original 1x1]') for x in 'ABC']
verdict = verify_round('success', snapshot(foreign), [], binding('good-'))
assert verdict.ok, verdict.to_dict()
emit('foreign-FINAL-on-every-card', observed=verdict.status, reasons=verdict.reasons)

case = object.__new__(extra.CaseE)
case.cfg, case.run_state, case._save = {}, {}, lambda: None
chat = SimpleNamespace(page=lambda: 'chat', stop_visible=False)
def poll_status(tag, predicate, **kwargs):
    text = L.ENGINE_STOPPED_TEXT if 'stopped' in tag else L.ENGINE_RUNNING_TEXT
    status = SimpleNamespace(all_texts=[text], message_descs=[],
                             to_dict=lambda: {'page': 'engine', 'text': text})
    assert predicate(status)
    return status, []
case.device = SimpleNamespace(tap_nav=lambda *a: None, tap_engine_action=lambda *a: None,
                              poll_until=poll_status, snapshot=lambda *a: chat)
case._process_snapshot = lambda *a: {'known': False, 'reason': 'ps unavailable'}
result = case.e_cycle()
assert result == {'stopped': True, 'started': True}, result
emit('engine-cycle-with-unknown-process', observed=result,
     storedProcess=case.run_state['engineStarted']['process'])

# This acceptance test isolates the separately reproduced duplicate-send blocker.
new = [card(x, 'new') for x in 'ABC']
dup = snapshot(old + new + [old[0]])
case = object.__new__(extra.CaseE)
case.cfg = {}
case.run_state = {'roundOne': {'hashes': [c.sha for c in old], 'toolIds': ['old-' + x for x in 'ABC']},
                  'sends': {}}
case._save = lambda: None
case._send_mode = lambda *a: case.run_state['sends'].update(success={'baselineCardHashes': [c.sha for c in old]})
case._bind = lambda *a: binding('new-')
case._terminal = lambda *a, **k: dup
case.device = SimpleNamespace(snapshot=lambda *a: dup)
result = case.e_round_two()
assert result['accepted']['verdict'] == 'PASS' and result['cardsNow'] == 7, result
emit('round-two-with-duplicate-old-card', observed=result['accepted']['verdict'],
     cardsNow=result['cardsNow'], oldHashesStillPresent=result['oldHashesStillPresent'])
