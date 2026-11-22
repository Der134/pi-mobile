from pathlib import Path
import datetime
import hashlib
import json

out = Path(__file__).resolve().parent
def read(name):
    return json.loads((out / name).read_text(encoding='utf-8-sig'))
roots = [read('TEMP.json')['root'], read('DS1-R1-EXCEPTION-COMMAND.json')['root'], read('DS2-R1-SCRIPT-PROOFS.json')['workRoot'], *read('DS3-STATE-PROBE-TEMPS.json')['roots']]
roots = list(dict.fromkeys(roots))
ownership = {'classification': 'FACT', 'roots': roots, 'sourceRecords': ['TEMP.json', 'DS1-R1-EXCEPTION-COMMAND.json', 'DS2-R1-SCRIPT-PROOFS.json', 'DS3-STATE-PROBE-TEMPS.json'], 'oldRetainedRootsNotIncluded': True}
(out / 'OWNED-TEMPS.json').write_text(json.dumps(ownership, indent=2), encoding='utf8')
cleanup = {'classification': 'FACT', 'at': datetime.datetime.now().astimezone().isoformat(), 'attempt': {'action': 'Native inline PowerShell: validate absolute owned TEMP roots and old-root exclusion, then Remove-Item -LiteralPath -Recurse and read back', 'toolResult': 'CreateProcess rejected: blocked by policy', 'processCreated': False, 'deletionExecuted': False}, 'roots': [{'path': p, 'existsAfterRejectedCall': Path(p).exists(), 'state': 'retained; no retry'} for p in roots], 'oldDeniedOrSignatureBlockedRootsTouched': False, 'policyOverrideOrAlternateRetry': False, 'residual': {'classification': 'UNKNOWN', 'scope': 'An early DS3 negative-suite invocation did not scope TEMP/TMP; its unnamed tempfile roots were not individually recorded', 'action': 'No broad prefix deletion; retained because exact ownership cannot now be proven', 'closure': 'Identify exact paths and ownership from trace/created evidence before any deletion; no current deletion retry authorized by this record', 'laterRuns': 'Scoped under the owned root'}}
(out / 'CLEANUP.json').write_text(json.dumps(cleanup, indent=2, ensure_ascii=False), encoding='utf8')
changes = {'classification': 'FACT', 'sharedPipocketChanges': [], 'originalWorkerDeliveryChanges': [], 'newDeliveryRoot': str(out), 'projectDocuments': read('PROJECT-RECORD-CHANGES.json')['changes'], 'narrowPatchFiles': read('small-fixes/VERIFICATION.json')['files'], 'notes': ['No device actions, APK builds, paid calls, or commits', 'Old retained roots untouched; new cleanup was rejected before process creation', 'No new permanent AGENTS rules; existing rules already cover observed failures']}
(out / 'CHANGED_FILES.json').write_text(json.dumps(changes, indent=2, ensure_ascii=False), encoding='utf8')
operations = []
for name in ['PATCH-REPLAY.json', 'STACK-red.json', 'STACK-green.json', 'ANALYZE.json', 'DS1-R1-EXCEPTION-COMMAND.json', 'NO-DEVICE-RERUNS.json', 'DS3-NEGATIVES-portable-command.json', 'WRAPPER-ENTRY-CHECK.json', 'WRAPPER-AST.json', 'DS2-R1-SCRIPT-PROOFS.json', 'DS3-STATE-PROOFS.json', 'FINAL-VERIFICATION.json', 'CLEANUP.json']:
    operations.append({'record': name, 'sha256': hashlib.sha256((out / name).read_bytes()).hexdigest(), 'kind': 'command/test result or scope-bound evidence; read referenced JSON for exit and mocked/real boundary'})
(out / 'OPERATIONS.jsonl').write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in operations), encoding='utf8')
print(json.dumps({'ownedRootsRetained': len(roots), 'readbackExists': sum(1 for p in roots if Path(p).exists()), 'cleanupRejectedBeforeExecution': True}))
