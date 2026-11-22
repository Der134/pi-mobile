"""Read-only W0-F documentation check. Args: fixed upstream directory, original snapshot."""
from pathlib import Path
import hashlib
import json
import re
import sys

directory = Path(__file__).resolve().parent
upstream = Path(sys.argv[1])
baseline = Path(sys.argv[2])
revised = directory / 'pi-1.3-to-1.5-audit-2026-11-04.md'
old = baseline.read_text(encoding='utf8')
new = revised.read_text(encoding='utf8')

def matrix(text):
    lines = re.findall(r'^\| ([a-z-]+-\d{3})<br>.*$', text, re.M)
    assert len(lines) == len(set(lines)) == 377
    return {match[1]: match[0].split(' | ') for match in
            re.finditer(r'^\| ([a-z-]+-\d{3})<br>.*$', text, re.M)}

before, after = matrix(old), matrix(new)
assert before.keys() == after.keys()
assert all(before[key][:3] == after[key][:3] for key in before)
assert [key for key in before if before[key] != after[key]] == ['ai-033']
expected = set()
for package in ('coding-agent', 'ai', 'agent', 'mcp', 'codemode', 'schema',
                'tui', 'durable', 'chord', 'env', 'telemetry'):
    version = None
    for number, line in enumerate((upstream / f'packages/{package}/CHANGELOG.md')
                                 .read_text(encoding='utf8').splitlines(), 1):
        heading = re.match(r'## \[([\d.]+)\]', line)
        if heading:
            version = heading[1]
        if version in ('1.4.0', '1.5.0') and line.startswith('- '):
            expected.add((package, number))
actual = set()
for row in after.values():
    match = re.search(r'packages/([^/]+)/CHANGELOG.md#L(\d+)', row[1])
    assert match
    actual.add((match[1], int(match[2])))
assert actual == expected and len(actual) == 377
transcript = (upstream / 'packages/ai/src/utils/transcript.ts').read_text(encoding='utf8').splitlines()
assert len(transcript) == 263
assert transcript[251].startswith('export function resolveTranscriptTools(')
assert transcript[262] == '}'
assert 'transcript.ts:230–271' not in new and 'transcript.ts#L230-L271' not in new
ranges = re.findall(r'https://github.com/earendil-works/pi/blob/'
                    r'f9a26365568127461c47a07a37dcb42c140a3ac5/'
                    r'([^\s)#]+)#L(\d+)(?:-L(\d+))?', new)
for path, first, last in ranges:
    count = len((upstream / path).read_text(encoding='utf8').splitlines())
    assert 1 <= int(first) <= int(last or first) <= count, (path, first, last, count)
for token in ('P-Q-C', 'P-Q-S', 'isSplitTurn=false', 'messagesToSummarize.length>0',
              'turnPrefixMessages.length=0', 'isSplitTurn=true', 'turnPrefixMessages.length>0',
              '生成2、历史摘要1、前缀摘要0，共3', '2/1/1=4', 'UNKNOWN/未准备'):
    assert token in new, token
result = {'source_rows': 377, 'unique_ids': 377, 'source_columns_preserved': 377,
          'changed_matrix_rows': ['ai-033'], 'transcript_lines': 263,
          'function_range': [252, 263], 'fixed_link_ranges_checked': len(ranges),
          'range_errors': 0, 'revised_sha256': hashlib.sha256(revised.read_bytes()).hexdigest(),
          'runtime_probes_executed': False}
print(json.dumps(result, ensure_ascii=False, indent=2))
