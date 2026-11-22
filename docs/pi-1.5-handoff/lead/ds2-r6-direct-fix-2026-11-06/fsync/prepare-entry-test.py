from pathlib import Path
import tarfile

out = Path(__file__).parent
root = Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
support = root/'ds1-fsync-rfc/support'
file = support/'npm/lib/cli.js'
assert file.exists() and file.stat().st_size == 0
with tarfile.open(root/'app/assets/engine/npm.tgz', 'r:gz') as tgz:
    original = tgz.extractfile('npm/lib/cli.js').read()
assert len(original) == 419
file.write_bytes(original)
print('restored previously truncated isolated test file from fixed npm.tgz')
