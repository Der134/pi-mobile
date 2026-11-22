"""Read-only consumer/source audit. Run from any cwd; never reads user config."""
from pathlib import Path
import difflib
import hashlib
import json
import re
import subprocess
import zipfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
ARCHIVE = ROOT / 'docs/pi-1.5-handoff/C3-R4/final/candidate-source.zip'
FILES = [
    'app/lib/settings_manager.dart', 'app/lib/settings_page.dart',
    'app/lib/ui/providers_page.dart', 'app/lib/config_store.dart',
    'app/lib/providers.dart', 'app/lib/model_picker.dart',
    'app/lib/extension_ui.dart', 'app/lib/extension_ui_host.dart',
    'app/lib/engine_setup.dart', 'app/lib/engine_log.dart', 'app/pubspec.yaml',
]
PATTERNS = {
    'models_schema': r'models\.schema',
    'generated_models_document': r'models-configuration\.md',
    'raw_json_editor': r'JsonEditor|JSON.{0,12}编辑|编辑.{0,12}JSON|rawJson|raw_json',
    'schema_uri_association': r'json\.schemas|schemaAssociations|schemaUri|schemaURI',
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def dump(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def git(args, cwd):
    p = subprocess.run(['git', *args], cwd=cwd, capture_output=True, text=True, encoding='utf-8')
    return {'args': args, 'cwd': str(cwd), 'exitCode': p.returncode, 'stdout': p.stdout, 'stderr': p.stderr}

with zipfile.ZipFile(ARCHIVE) as z:
    members = [n for n in z.namelist() if n.startswith('app/lib/') and n.endswith('.dart')]
    scans = []
    for name, pattern in PATTERNS.items():
        hits = []
        for member in members:
            for line, text in enumerate(z.read(member).decode('utf-8-sig').splitlines(), 1):
                if re.search(pattern, text, re.I):
                    hits.append({'member': member, 'line': line, 'text': text})
        scans.append({'name': name, 'pattern': pattern, 'hits': hits})
    comparison = []
    for member in FILES:
        frozen = z.read(member)
        shared = (ROOT / 'pipocket' / member).read_bytes()
        a = shared.decode('utf-8-sig').splitlines()
        b = frozen.decode('utf-8-sig').splitlines()
        comparison.append({
            'member': member,
            'candidateBytes': len(frozen), 'candidateSha256': sha(frozen),
            'sharedBytes': len(shared), 'sharedSha256': sha(shared),
            'byteEqual': frozen == shared, 'linesEqual': a == b,
            'textDiff': list(difflib.unified_diff(a, b, fromfile='shared/' + member, tofile='C3-R4-final/' + member)),
        })
    excerpt_ranges = {
        'app/lib/settings_manager.dart': [(28, 63), (276, 374)],
        'app/lib/settings_page.dart': [(209, 215), (763, 804), (881, 890), (1161, 1170), (1297, 1310)],
        'app/lib/ui/providers_page.dart': [(26, 45), (140, 178), (261, 293), (333, 408)],
        'app/lib/extension_ui_host.dart': [(116, 145)],
        'app/lib/extension_ui.dart': [(54, 60), (150, 160)],
        'app/lib/config_store.dart': [(12, 63)],
        'app/lib/model_picker.dart': [(27, 67)],
        'app/lib/engine_log.dart': [(216, 225)],
        'app/lib/providers.dart': [(100, 107)],
    }
    excerpts = []
    for member, ranges in excerpt_ranges.items():
        lines = z.read(member).decode('utf-8-sig').splitlines()
        for start, end in ranges:
            excerpts.append({'member': member, 'start': start, 'end': min(end, len(lines)),
                             'lines': [{'line': i, 'text': lines[i-1]} for i in range(start, min(end, len(lines))+1)]})

dump('SOURCE-VERIFY.json', {
    'classification': 'FACT', 'scope': 'read-only source; not a device or editor execution',
    'sourceArchive': str(ARCHIVE.relative_to(ROOT)), 'sourceArchiveSha256': sha(ARCHIVE.read_bytes()),
    'libDartMembers': len(members), 'scans': scans, 'comparison': comparison,
    'git': [git(['rev-parse', 'HEAD'], ROOT), git(['rev-parse', 'HEAD'], ROOT / 'pipocket')],
})
dump('SOURCE-EXCERPTS.json', excerpts)
dump('SHA256.json', [{'path': p.name, 'bytes': p.stat().st_size, 'sha256': sha(p.read_bytes())}
                     for p in sorted(OUT.iterdir()) if p.is_file() and p.name != 'SHA256.json'])
print(json.dumps({'classification': 'FACT', 'archiveSha256': sha(ARCHIVE.read_bytes()),
                  'libDartMembers': len(members), 'scanHits': {s['name']:len(s['hits']) for s in scans},
                  'files': len(comparison), 'productFilesChanged': 0}, ensure_ascii=False))
