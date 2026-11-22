import hashlib, json, os, pathlib, shutil, subprocess, tarfile, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = pathlib.Path(__file__).resolve().parent
HAND = ROOT / 'docs/pi-1.5-handoff'

def digest(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()

def run(args, cwd, label):
    p = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    (OUT / (label + '.stdout')).write_bytes(p.stdout)
    (OUT / (label + '.stderr')).write_bytes(p.stderr)
    with (OUT / 'commands.jsonl').open('a', encoding='utf-8') as f:
        f.write(json.dumps({'argv': [str(a) for a in args], 'cwd': str(cwd), 'exit': p.returncode, 'stdout': label+'.stdout', 'stderr': label+'.stderr'})+'\n')
    if p.returncode: raise RuntimeError(label + ' failed: ' + str(p.returncode))

def main():
    for base, manifest, name in [(HAND/'C3', HAND/'C3/SHA256.json', 'C3'), (HAND/'lead/W4-followup', HAND/'lead/W4-followup/SHA256.json', 'W4-followup')]:
        entries = json.loads(manifest.read_text(encoding='utf-8-sig'))
        if not isinstance(entries, list):
            (OUT/(name+'-manifest-format.json')).write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding='utf-8')
            continue
        checked=[]
        for e in entries:
            p = base / e['path']
            actual = digest(p) if p.is_file() else None
            checked.append({'path': e['path'], 'expected': e['sha256'], 'actual': actual, 'match': actual == e['sha256'].lower(), 'bytes_expected': e.get('bytes'), 'bytes_actual': p.stat().st_size if p.is_file() else None})
        (OUT/(name+'-input-check.json')).write_text(json.dumps(checked, ensure_ascii=False, indent=2),encoding='utf-8')
    for repo, name in [(ROOT,'root'),(ROOT/'pipocket','app')]:
        run(['git','rev-parse','HEAD'],repo,name+'-head')
        run(['git','status','--porcelain=v1','--untracked-files=all'],repo,name+'-status')
        run(['git','diff','--name-only'],repo,name+'-tracked-diff')
    if (OUT/'app-head.stdout').read_text().strip() != '7182ed947b97aba909dd39858d0ac0455b53262f': raise RuntimeError('app HEAD drift')
    if (OUT/'app-tracked-diff.stdout').read_bytes().strip(): raise RuntimeError('tracked changes require comparison')
    temp=pathlib.Path(tempfile.mkdtemp(prefix='pipocket-C3-R2-', dir=r'C:\Users\12648\AppData\Local\Temp'))
    (OUT/'temp-path.txt').write_text(str(temp),encoding='utf-8')
    repo=temp/'repo'; repo.mkdir()
    archive=temp/'tracked.tar'
    run(['git','archive','--format=tar','--output='+str(archive),'HEAD'],ROOT/'pipocket','archive')
    with tarfile.open(archive) as tar:
        for m in tar.getmembers():
            if pathlib.PurePosixPath(m.name).name.lower() == 'auth.json': raise RuntimeError('tracked auth.json forbidden')
            if m.issym() or m.islnk() or '..' in pathlib.PurePosixPath(m.name).parts: raise RuntimeError('unsafe archive member')
        tar.extractall(repo, filter='data')
    run(['git','init','-q'],repo,'git-init')
    patches=[HAND/'W3/W3-text.patch',HAND/'W4/patches/app-proto/app-proto.patch',HAND/'lead/W4-followup/stable-fixes.patch',HAND/'C3/status-tests.patch']
    expected=['65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c','ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282']
    asset=HAND/'W3/candidate/app/assets/engine/pi.tgz'
    if [digest(asset),digest(patches[1])] != expected: raise RuntimeError('asset or W4 hash mismatch')
    for i,p in enumerate(patches):
        run(['git','apply','--check',str(p)],repo,f'patch-{i}-check')
        run(['git','apply',str(p)],repo,f'patch-{i}-apply')
        if i == 0: shutil.copyfile(asset,repo/'app/assets/engine/pi.tgz')
    manifest=json.loads((repo/'app/assets/engine/engine_manifest.json').read_text(encoding='utf-8'))
    if manifest.get('assetVersion') != 13 or manifest.get('piVersion') != '1.5.0': raise RuntimeError('asset manifest mismatch')
    inputs=[ROOT/'AGENTS.md',ROOT/'PROJECT.md',ROOT/'TODO.md',ROOT/'MEMORY.md',HAND/'lead/C3-review/REVIEW.md',HAND/'C3/REPORT.md',HAND/'C3/SHA256.json',HAND/'lead/W4-followup/REVIEW.md',HAND/'lead/W4-prompts-2026-11-05/C3.md',HAND/'W3/W3-ENGINE.md',HAND/'W4/README.md',HAND/'lead/W4-followup/startup-candidate.patch',HAND/'C3/pubspec-tested.lock',asset,*patches]
    result={'inputs':[{ 'path':str(p), 'bytes':p.stat().st_size,'sha256':digest(p)} for p in inputs], 'temp':str(temp), 'manifest':manifest,'candidate_asset_sha256':digest(repo/'app/assets/engine/pi.tgz')}
    (OUT/'input-hashes.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print('prepared',temp)

if __name__=='__main__': main()
