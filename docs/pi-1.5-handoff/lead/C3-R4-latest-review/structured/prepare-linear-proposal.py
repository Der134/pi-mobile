from pathlib import Path
import json,shutil

out=Path(__file__).resolve().parent
variant=Path(json.loads((out/'variant-inputs.json').read_text(encoding='utf8'))['variant'])
proposal=variant.parent/'variant-linear-proposal'
shutil.copytree(variant/'app',proposal/'app')
file=proposal/'app/lib/engine_log.dart'
raw=file.read_bytes()
text=raw.decode('utf8')
old=r'((?:\\\\.|[^\\]|\\(?!"))*)'
new=r'((?:[^\\]|\\\\(?:\\.|[^\\])|\\(?!["\\]))*)'
assert text.count(old)==1
file.write_bytes(text.replace(old,new).encode('utf8'))
print('one regex line changed in proposal only')
