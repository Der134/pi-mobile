from pathlib import Path
import json
out=Path(__file__).resolve().parent
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
app=work/'candidate/ds6/ds6_app_runner.py'
b=app.read_bytes();eol=b'\r\n' if b'\r\n' in b else b'\n'
a='''    dev.shell("mkdir -p " + shlex.quote(prefix))
    storage_real = readlink(dev, "/sdcard")'''.replace('\n',eol.decode()).encode()
c='''    storage_real = readlink(dev, "/sdcard")'''.encode()
assert b.count(a)==1;b=b.replace(a,c)
a='''    prefix_real = require_readlink_equal(dev, prefix, "public probe prefix", storage_real + "/Download/ds6-app-r1")
    run_root = public_run_root(series)'''.replace('\n',eol.decode()).encode()
c='''    prefix_real = require_readlink_equal(dev, prefix, "public probe prefix", storage_real + "/Download/ds6-app-r1")
    dev.shell("mkdir -p " + shlex.quote(prefix))
    require_readlink_equal(dev, prefix, "public probe prefix", prefix_real)
    run_root = public_run_root(series)'''.replace('\n',eol.decode()).encode()
assert b.count(a)==1;app.write_bytes(b.replace(a,c))
common=work/'candidate/ds6/ds6_common.py'
b=common.read_bytes();eol=b'\r\n' if b'\r\n' in b else b'\n'
a='''    expected = {
        "serial": exp["serial"],'''.replace('\n',eol.decode()).encode()
c='''    if not isinstance(series, dict):
        raise InputRejected("app series must be an object")
    for key in ("seriesId", "run_id", "nonce"):
        if not isinstance(series.get(key), str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", series[key]):
            raise InputRejected("app series has an unsafe identity field: " + key)
    if series.get("fixture") not in ("matrix", "fresh") or series.get("fresh") is not (series["fixture"] == "fresh"):
        raise InputRejected("app series fixture/fresh identity is inconsistent")
    # Artifact copies can move; later saves must target the path actually supplied by
    # this invocation, never a stale or edited host path from the input JSON.
    series["outDir"] = os.path.abspath(out_dir)
    expected = {
        "serial": exp["serial"],'''.replace('\n',eol.decode()).encode()
assert b.count(a)==1;common.write_bytes(b.replace(a,c))
print('Public canonical prefix checked before write; persisted identities and current output directory validated')
