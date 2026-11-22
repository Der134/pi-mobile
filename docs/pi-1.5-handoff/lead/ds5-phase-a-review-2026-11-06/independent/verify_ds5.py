"""Read-only checks of DS5 delivery; no extraction, installation or build."""
import collections
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import tarfile
import zipfile

ROOT = Path('F:/workspace/pi-mobile')
OUT = Path(__file__).resolve().parent
DS5 = ROOT / 'docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16'
DSR = ROOT / 'docs/pi-1.5-handoff/deepseek-workers/DS-R-04'
SOURCE = ROOT / 'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip'
DS4 = ROOT / 'docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R1/run2-20261106-0525/bundles/schema-documents-bundle-runtime.zip'

def sha(b): return hashlib.sha256(b).hexdigest()
def file_sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1048576), b''): h.update(b)
    return h.hexdigest()
def dump(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
def verify_delivery(base):
    raw = (base / 'SHA256.json').read_bytes()
    m = json.loads(raw)
    files = m['files']
    if isinstance(files, list):
        files = {x.get('path', x.get('relativePath')): x for x in files}
    passes = []
    for _ in range(2):
        mismatches = []
        for rel, rec in files.items():
            p = base / rel
            expected = rec if isinstance(rec, str) else rec['sha256']
            if not p.is_file(): mismatches.append({'path': rel, 'error': 'missing'}); continue
            actual = file_sha(p)
            if actual != expected or (isinstance(rec, dict) and 'bytes' in rec and p.stat().st_size != rec['bytes']):
                mismatches.append({'path': rel, 'actual': actual, 'expected': expected})
        passes.append({'matched': len(files) - len(mismatches), 'mismatches': mismatches})
    actual = {p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file()}
    return {'manifestSha256': sha(raw), 'manifestBytes': len(raw), 'listedCount': len(files), 'actualCount': len(actual),
            'unlisted': sorted(actual-set(files)), 'listedBytes': sum((base/r).stat().st_size for r in files), 'reads': passes}

def tar_inventory(data):
    files = {}; dirs = []; unsafe = []; dupes = []; other = []
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as t:
        seen = set()
        for m in t:
            n = m.name.replace('\\', '/')
            if n in seen: dupes.append(n)
            seen.add(n)
            if n.startswith('/') or '..' in PurePosixPath(n).parts or (len(n)>1 and n[1]==':'):
                unsafe.append(n)
            if m.isfile(): files[n] = {'sha256': sha(t.extractfile(m).read()), 'bytes': m.size}
            elif m.isdir(): dirs.append(n)
            else: other.append({'name': n, 'type': repr(m.type), 'link': m.linkname})
    return {'files': files, 'directories': dirs, 'unsafe': unsafe, 'duplicates': dupes, 'other': other}

def main():
    assert os.environ['TEMP'].replace('\\','/').lower() == 'd:/piandroidtemp/temp'
    result = {'classification': 'FACT', 'environment': {k: os.environ.get(k) for k in ('TEMP','TMP','TMPDIR','PI_ANDROID_WORKSPACE_ROOT')},
              'notRun': ['build', 'host CLI/runtime suites', 'devices', 'recovery installation'],
              'ds5Delivery': verify_delivery(DS5), 'dsrDelivery': verify_delivery(DSR)}
    apk = DS5 / 'artifacts/pipocket-engine17-ds5precheck-debug.apk'
    with zipfile.ZipFile(apk) as a, zipfile.ZipFile(SOURCE) as s:
        result['source'] = {'sha256': file_sha(SOURCE), 'bytes': SOURCE.stat().st_size, 'members': len(s.infolist()), 'zipTest': s.testzip()}
        tsvraw = (DS5/'checks/SOURCE-MANIFEST.tsv').read_bytes()
        rows = [r.split('\t') for r in tsvraw.decode('utf-8').splitlines()]
        mismatches = []
        for name, expected, size, mode in rows:
            b = s.read(name)
            if sha(b) != expected or len(b) != int(size): mismatches.append(name)
        canonical = '\n'.join('\t'.join(r) for r in rows)+'\n'
        result['sourceManifest'] = {'rows': len(rows), 'perFileMismatches': mismatches,
            'manifestBytesSha256': sha(tsvraw), 'lfNormalizedSha256': sha(canonical.encode()),
            'containsCRLF': b'\r\n' in tsvraw, 'recordedModes': dict(collections.Counter(r[3] for r in rows)),
            'recipeFromSource': "st.S_IMODE(p.stat().st_mode), formatted :04o, sorted text lines, LF separators and final LF; hash UTF-8 LF bytes before write_text Windows newline conversion"}
        assets = {}
        for n in ('pi.tgz','npm.tgz','engine_manifest.json','lens-assets.tgz'):
            b = a.read('assets/flutter_assets/assets/engine/'+n)
            original = s.read('app/assets/engine/'+n)
            assets[n] = {'sha256': sha(b), 'bytes': len(b), 'source16Sha256': sha(original), 'equalsSource16': b==original}
            if n == 'pi.tgz':
                pi = tar_inventory(b); oldpi = tar_inventory(original)
            if n == 'npm.tgz': npm = tar_inventory(b)
        expected_pi = (DS5/'after-images/pi-asset17-provisional.tgz').read_bytes()
        assets['pi.tgz']['equalsDeliveryAfterImage'] = assets['pi.tgz']['sha256'] == sha(expected_pi)
        result['apk'] = {'sha256': file_sha(apk), 'bytes': apk.stat().st_size, 'memberCount': len(a.infolist()),
            'zipTest': a.testzip(), 'duplicateNames': [n for n,c in collections.Counter(a.namelist()).items() if c>1],
            'abiDirs': sorted({n.split('/')[1] for n in a.namelist() if n.startswith('lib/')}), 'assets': assets}
        result['lensAdditionalBindings'] = {}
        for apk_path, source_path in [
            ('lib/arm64-v8a/libast_grep.so','app/android/app/src/main/jniLibs/arm64-v8a/libast_grep.so'),
            ('assets/flutter_assets/assets/engine/lens-assets-manifest.json','app/assets/engine/lens-assets-manifest.json')]:
            actual = a.read(apk_path); original = s.read(source_path)
            result['lensAdditionalBindings'][apk_path] = {'apkSha256':sha(actual),'sourceSha256':sha(original),'bytes':len(actual),'equal':actual==original}
        result['piSafety'] = {k: v for k,v in pi.items() if k!='files'}
        result['piSafety']['fileCount'] = len(pi['files'])
        result['piDiff'] = {'changed': [n for n in pi['files'].keys() & oldpi['files'].keys() if pi['files'][n]!=oldpi['files'][n]],
            'added': sorted(pi['files'].keys()-oldpi['files'].keys()), 'removed': sorted(oldpi['files'].keys()-pi['files'].keys()),
            'same': sum(pi['files'][n]==oldpi['files'][n] for n in pi['files'].keys() & oldpi['files'].keys())}
        with zipfile.ZipFile(DS4) as d:
            bundle = {n: {'sha256': sha(d.read(n)), 'bytes': d.getinfo(n).file_size} for n in d.namelist() if not n.endswith('/')}
            actual = {n.removeprefix('pi-apk/dist/bundle/'): rec for n,rec in pi['files'].items() if n.startswith('pi-apk/dist/bundle/')}
            result['ds4Bundle'] = {'zipSha256': file_sha(DS4), 'zipFiles': len(bundle), 'piFiles': len(actual), 'match': actual==bundle,
                'missing': sorted(bundle.keys()-actual.keys()), 'extra': sorted(actual.keys()-bundle.keys()),
                'mismatches': sorted(n for n in bundle.keys() & actual.keys() if bundle[n]!=actual[n])}
        result['npm'] = {'fileCount': len(npm['files']), 'directoryCount': len(npm['directories']),
            'unsafe': npm['unsafe'], 'duplicates': npm['duplicates'], 'other': npm['other'],
            'topPrefixes': dict(collections.Counter(n.split('/')[0] for n in list(npm['files'])+npm['directories']))}
        result['sourceFileMapSha256'] = sha(json.dumps({r[0]:r[1] for r in rows},sort_keys=True).encode())
    cmds = [('aapt', ['D:/Android/sdk/build-tools/36.0.0/aapt.exe','dump','badging',str(apk)]),
            ('apksigner', ['D:/Android/sdk/build-tools/36.0.0/apksigner.bat','verify','--verbose','--print-certs',str(apk)])]
    env = os.environ.copy(); env['JAVA_HOME'] = 'C:/Program Files/Java/jdk-22'
    for label, cmd in cmds:
        r = subprocess.run(cmd, capture_output=True, env=env)
        (OUT/(label+'.stdout.txt')).write_bytes(r.stdout); (OUT/(label+'.stderr.txt')).write_bytes(r.stderr)
        result[label] = {'argv': cmd, 'exit': r.returncode, 'stdoutSha256': sha(r.stdout), 'stderrSha256': sha(r.stderr)}
    result['pass'] = (
        all(not p['mismatches'] for base in ('ds5Delivery','dsrDelivery') for p in result[base]['reads'])
        and not result['sourceManifest']['perFileMismatches'] and result['ds4Bundle']['match']
        and result['source']['zipTest'] is None and result['apk']['zipTest'] is None
        and not result['apk']['duplicateNames'] and result['apk']['abiDirs']==['arm64-v8a']
        and all(not result['piSafety'][k] for k in ('unsafe','duplicates','other'))
        and all(not result['npm'][k] for k in ('unsafe','duplicates','other'))
        and all(r['equal'] for r in result['lensAdditionalBindings'].values())
        and result['aapt']['exit']==0 and result['apksigner']['exit']==0)
    dump('RESULT.json', result)
    print(json.dumps({k:result[k] for k in ('ds5Delivery','dsrDelivery','sourceManifest','ds4Bundle','piDiff','aapt','apksigner','pass')},ensure_ascii=False,indent=2))
    return 0 if result['pass'] else 1

if __name__=='__main__': raise SystemExit(main())
