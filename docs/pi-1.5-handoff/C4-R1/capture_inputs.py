from pathlib import Path
import hashlib, json, subprocess
from datetime import datetime, timezone

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
HANDOFF = ROOT / 'docs/pi-1.5-handoff'
paths = [ROOT / n for n in ['AGENTS.md', 'PROJECT.md', 'TODO.md', 'MEMORY.md', 'docs/pi-1.5-dispatch-v3-2026-11-04.md']]
paths += [HANDOFF / n for n in [
    'lead/W4-prompts-2026-11-05/C4.md', 'lead/W4-followup/REVIEW.md',
    'lead/W4-followup/SHA256.json', 'lead/W4-followup/stable-fixes.patch',
    'W0-F/pi-1.3-to-1.5-audit-2026-11-04.md', 'W0-F/W0-F.md',
    'W1/W1-EXTENSIONS.md', 'W3/W3-ENGINE.md', 'W3/W3-text.patch',
    'W3/candidate/app/assets/engine/pi.tgz', 'W3/candidate/app/assets/engine/engine_manifest.json',
    'W4/README.md', 'W4/packages/W4-PACKAGES.md', 'W4/packages/proposals-for-app.md',
    'W4/patches/app-proto/app-proto.patch', 'W4-review/REVIEW.md', 'lead/W4-acceptance.md',
    'C1-R4/followup-20261105-a1dca478/OPEN-ITEMS.json',
    'C1-R4/evidence/source-audit/model-field-guidance.json', 'lead/C1-R4-review/REVIEW.md',
    'C1-R5/CONSUMER-HANDOFF.md', 'C1-R5/consumers/FIELD-44.json', 'C1-R5/consumers/FIELD-44.md',
    'C1-R5/consumers/sources/official/models.schema.json',
    'C3-R4/REPORT.md', 'C3-R4/final/candidate-source.zip', 'C3-R4/final/frozen.json',
    'C3-R4/final/apk-binding.json', 'C3-R4/final/pipocket-C3-R4-debug.apk',
]]
rows = []
for path in paths:
    data = path.read_bytes()
    rows.append({'path': path.relative_to(ROOT).as_posix(), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
heads = {}
for name, path in [('root', ROOT), ('pipocket', ROOT/'pipocket')]:
    heads[name] = subprocess.check_output(['git', '-C', str(path), 'rev-parse', 'HEAD'], text=True).strip()
    state = subprocess.run(['git', '-C', str(path), 'status', '--short', '-uno'], capture_output=True, check=True)
    (OUT / (name + '-tracked-status.txt')).write_bytes(state.stdout)
(OUT/'INPUTS-SHA256.json').write_text(json.dumps({'capturedUtc': datetime.now(timezone.utc).isoformat(), 'heads': heads, 'inputs': rows}, indent=2)+'\n', encoding='utf-8')
print(json.dumps({'inputs': len(rows), 'heads': heads}))
