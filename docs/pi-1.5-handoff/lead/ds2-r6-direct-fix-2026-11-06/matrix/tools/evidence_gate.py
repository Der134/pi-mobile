#!/usr/bin/env python3
"""Byte-preserving collection and conservative offline event checks. No device I/O."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import uuid
import xml.etree.ElementTree as ET


def digest(data):
    return hashlib.sha256(data).hexdigest()


def create_attempt(root, binding):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError('output root must be an existing owned directory')
    for key in ('device', 'package', 'apk_sha256', 'fixture_sha256'):
        if not binding.get(key):
            raise ValueError('missing binding: ' + key)
    for key in ('apk_sha256', 'fixture_sha256'):
        value = binding[key]
        if len(value) != 64 or any(c not in '0123456789abcdef' for c in value):
            raise ValueError('invalid SHA-256: ' + key)
    attempt = root / ('attempt-' + uuid.uuid4().hex)
    attempt.mkdir()
    record = dict(binding, attempt_id=attempt.name)
    (attempt / 'binding.json').write_bytes((json.dumps(record, sort_keys=True, indent=2) + '\n').encode())
    return attempt


def capture(attempt, label, raw):
    if not label or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789-_' for c in label):
        raise ValueError('invalid label')
    attempt = Path(attempt).resolve(strict=True)
    if not (attempt / 'binding.json').is_file() or not attempt.name.startswith('attempt-'):
        raise ValueError('not a bound attempt')
    if not isinstance(raw, bytes):
        raise TypeError('raw evidence must be bytes')
    name = label + '-' + uuid.uuid4().hex + '.bin'
    path = attempt / name
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    actual = path.read_bytes()
    if actual != raw:
        raise IOError('capture readback mismatch')
    return {'path': str(path), 'bytes': len(actual), 'sha256': digest(actual)}


def inspect_events(raw):
    """Reject malformed/mixed/truncated streams; describe evidence, never award a pass."""
    errors = []
    records = []
    if not raw.endswith(b'\n'):
        errors.append('missing-final-newline')
    for n, line in enumerate(raw.splitlines(), 1):
        try:
            obj = json.loads(line)
            if not isinstance(obj, dict):
                raise ValueError('not an object')
            records.append(obj)
        except (ValueError, UnicodeDecodeError):
            errors.append('invalid-json-line-%d' % n)
    ids = {(e.get('run_id'), e.get('nonce'), e.get('series_id')) for e in records}
    if len(ids) != 1 or not records or any(not v for v in next(iter(ids), ())):
        errors.append('missing-or-mixed-run-identity')
    seq = [e.get('seq') for e in records]
    if seq != list(range(1, len(records) + 1)):
        errors.append('noncontiguous-sequence')
    types = {}
    marks = []
    for e in records:
        typ = e.get('type')
        types[typ] = types.get(typ, 0) + 1
        data = e.get('data') or {}
        if typ == 'tool_result' and data.get('toolName') == 'lens_diagnostic_mark':
            marks.append({'input': data.get('input'), 'isError': data.get('isError')})
    starts = [e.get('data') or {} for e in records if e.get('type') == 'fixture_start']
    processes = [{k: start.get(k) for k in ('pid', 'ppid', 'starttime', 'uid')} for start in starts]
    return {'bytes': len(raw), 'sha256': digest(raw), 'errors': errors, 'processes': processes,
            'run_identity': list(next(iter(ids))) if len(ids) == 1 else None,
            'event_types': types, 'mark_results': marks,
            'complete': False, 'status': 'UNKNOWN; validate against original fixture and device/session bindings'}


def composer_readback(xml_bytes, foreground_package, expected_package, expected_text):
    """Validate a caller-supplied fresh UI dump. Caller must verify its freshness."""
    if foreground_package != expected_package:
        raise ValueError('unexpected foreground package')
    try:
        tree = ET.fromstring(xml_bytes)
    except ET.ParseError as e:
        raise ValueError('invalid UI snapshot') from e
    nodes = [n for n in tree.iter('node') if n.get('class') == 'android.widget.EditText']
    if len(nodes) != 1:
        raise ValueError('composer count differs from one')
    node = nodes[0]
    if node.get('package') != expected_package or node.get('focused') != 'true':
        raise ValueError('composer identity or focus mismatch')
    if node.get('text') != expected_text:
        raise ValueError('composer text mismatch')
    return {'snapshot_sha256': digest(xml_bytes), 'composer_text_sha256': digest(expected_text.encode('utf-8'))}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('events', type=Path)
    args = p.parse_args()
    print(json.dumps(inspect_events(args.events.read_bytes()), indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
