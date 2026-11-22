"""Repair comments only, then strictly apply patches to frozen source in memory."""
import hashlib
import json
import re
import zipfile
from pathlib import Path

project = Path('F:/workspace/pi-mobile')
out = Path(__file__).parent
prior = out.parent / 'ds1-ds3-review-2026-11-06'
source = out.parent / 'direct-closeout-2026-11-06/FINAL16/candidate-source.zip'
def sha(data):
    return hashlib.sha256(data).hexdigest()
def apply_memory(original, patch):
    lines = original.decode('utf-8').replace('\r\n', '\n').splitlines(keepends=True)
    p = patch.decode('utf-8').replace('\r\n', '\n').splitlines(keepends=True)
    result, pos, i = [], 0, 0
    while i < len(p):
        if not p[i].startswith('@@ '):
            i += 1
            continue
        match = re.match(r'@@ -(\d+),(\d+) \+(\d+),(\d+) @@', p[i])
        if not match:
            raise ValueError('Unexpected hunk header')
        start, old_count, _, new_count = map(int, match.groups())
        if start - 1 < pos:
            raise ValueError('Overlapping hunk')
        result.extend(lines[pos:start-1])
        pos = start - 1
        i += 1
        consumed = produced = 0
        while i < len(p) and not p[i].startswith('@@ '):
            line = p[i]
            if line == '\n':
                break
            if line[0] in ' -':
                if lines[pos] != line[1:]:
                    raise ValueError('Context mismatch: ' + repr(line))
                pos += 1
                consumed += 1
            if line[0] in ' +':
                result.append(line[1:])
                produced += 1
            if line[0] not in ' +-':
                raise ValueError('Unexpected hunk line')
            i += 1
        if (consumed, produced) != (old_count, new_count):
            raise ValueError('Hunk counts mismatch')
    result.extend(lines[pos:])
    return ''.join(result)

fresh_before = (prior / 'tests-rfc-first-save-budget-narrow.patch').read_bytes()
old = (b'+    // RFC (DS1-after-lead16): the fresh path performs the real asset16 unpack\r\n'
       b'+    // (21,951 files / 356 MB): measured 90 s warm and >120 s cold on this host, so a\r\n'
       b'+    // flat 120 s gate sits inside the cache-noise band. Only the unpacking case gets a\r\n'
       b'+    // measured budget; every held-lock case keeps the original 120 s.\r\n')
new = (b'+    // Host-only allowance for unpacking the real asset16 archives.\r\n'
       b'+    // Observed overall time was 90 s; another run exceeded the 120 s gate.\r\n'
       b'+    // Cache state was not measured. Keep the original timing evidence\r\n'
       b'+    // and every assertion; held-lock cases retain the original 120 s.\r\n')
if fresh_before.count(old) != 1:
    raise ValueError('Original comment changed')
fresh_after = fresh_before.replace(old, new)
save_before = (prior / 'tests-rfc-closeout-first-save-budget-fixed.patch').read_bytes()
old2 = (b'+  // RFC (DS1-after-lead16): this case performs the real asset16 unpack; same\n'
        b'+  // measured budget reasoning as the r2 fresh case. Not applied by the worker.\n')
new2 = (b'+  // Host-only allowance for real asset16 unpacking; assertions are unchanged.\n'
        b'+  // Preserve the original 120 s observation; this is no device timing pass.\n')
if save_before.count(old2) != 1:
    raise ValueError('Original first-save comment changed')
save_after = save_before.replace(old2, new2)
with source.open('rb') as stream:
    source_sha = hashlib.file_digest(stream, 'sha256').hexdigest()
if source_sha != '7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659':
    raise ValueError('Frozen source changed')
records = []
with zipfile.ZipFile(source) as archive:
    for target, before, after, name in [
        ('app/test/host/ds1_r2_exception_host.dart', fresh_before, fresh_after, 'tests-host-fresh-budget.patch'),
        ('app/test/host/leader_settings_closeout_test.dart', save_before, save_after, 'tests-host-first-save-budget.patch'),
    ]:
        original = archive.read(target)
        previous = apply_memory(original, before)
        revised = apply_memory(original, after)
        def without_comments(text):
            return '\n'.join(line for line in text.splitlines() if not line.lstrip().startswith('//'))
        if without_comments(previous) != without_comments(revised):
            raise ValueError('Unexpected executable code change')
        (out / name).write_bytes(after)
        records.append({'file': name, 'sha256': sha(after), 'target': target,
                        'frozenTargetSha256': sha(original),
                        'normalizedRevisedTargetSha256': sha(revised.encode()),
                        'strictMemoryApply': True, 'onlyCommentsChangedSinceV1': True})
record = {'sourceSha256': source_sha, 'patches': records,
          'scope': 'Strict in-memory hunk/context checks and comment-only change checks, not git apply or Dart/runtime execution; prior parser checks remain prior evidence. Full final-byte suite is open.'}
(out / 'TEST-PATCH-VERIFY.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
print(json.dumps(record, indent=2))
