import concurrent.futures
import hashlib
import io
import json
import tarfile
import tomllib
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

OUT = Path(__file__).resolve().parent
OLD = OUT.parents[1] / 'C2-R4/resume-20261105'
rows = json.loads((OUT / 'missing-crate-sources.json').read_text(encoding='utf-8'))
# Resolve the proc-macro's absent repository using its sibling crate at the same VCS commit.
with tarfile.open(OLD / 'cargo-offline-registry.tar') as t:
    for m in t:
        if Path(m.name).name != 'crokey-1.5.0.crate':
            continue
        with tarfile.open(fileobj=io.BytesIO(t.extractfile(m).read()), mode='r:gz') as c:
            package = tomllib.loads(c.extractfile('crokey-1.5.0/Cargo.toml').read().decode())['package']
            vcs = json.loads(c.extractfile('crokey-1.5.0/.cargo_vcs_info.json').read())
            for row in rows:
                if row['package']['name'] == 'crokey-proc_macros':
                    assert row['vcs']['git']['sha1'] == vcs['git']['sha1']
                    row['package']['repository'] = package['repository']
                    row['repositoryEvidence'] = {'sibling': 'crokey-1.5.0.crate', 'sameVcsCommit': True}
        break

dest = OUT / 'upstream-notices'
dest.mkdir(exist_ok=True)

def fetch(row):
    package = row['package']
    repo = package.get('repository')
    if not repo:
        return {'crate': row['crate'], 'status': 'repository unresolved'}
    parsed = urlparse(repo)
    assert parsed.netloc.lower() == 'github.com'
    owner, name = parsed.path.strip('/').split('/')[:2]
    name = name.removesuffix('.git')
    commit = row['vcs']['git']['sha1']
    attempts = []
    for filename in ['LICENSE', 'LICENSE.md', 'LICENSE-MIT', 'COPYING', 'LICENCE']:
        url = f'https://raw.githubusercontent.com/{owner}/{name}/{commit}/{filename}'
        try:
            request = urllib.request.Request(url, headers={'User-Agent': 'PiPocket-source-audit'})
            with urllib.request.urlopen(request, timeout=15) as response:
                data = response.read()
                status = response.status
            attempts.append({'url': url, 'status': status})
        except urllib.error.HTTPError as error:
            attempts.append({'url': url, 'status': error.code})
            continue
        except urllib.error.URLError as error:
            attempts.append({'url': url, 'error': str(error.reason)})
            break
        target = dest / (package['name'] + '-' + package['version'] + '-' + filename)
        target.write_bytes(data)
        return {'crate': row['crate'], 'crateSha256': row['sha256'], 'declaredLicense': package.get('license'),
                'commit': commit, 'repositoryEvidence': row.get('repositoryEvidence', 'crate Cargo.toml'),
                'url': url, 'saved': target.relative_to(OUT).as_posix(), 'bytes': len(data),
                'sha256': hashlib.sha256(data).hexdigest(), 'attempts': attempts,
                'scope': 'pinned upstream text candidate; not a final distribution closure or legal opinion'}
    return {'crate': row['crate'], 'commit': commit, 'attempts': attempts, 'status': 'not retrieved'}

with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    results = list(pool.map(fetch, rows))
(OUT / 'upstream-notices.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'retrieved': sum('saved' in r for r in results), 'total': len(results),
                  'remaining': [r['crate'] for r in results if 'saved' not in r]}), flush=True)
