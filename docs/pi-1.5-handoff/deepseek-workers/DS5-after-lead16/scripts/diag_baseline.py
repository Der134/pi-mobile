import tarfile, json
from pathlib import Path
a = Path(r"D:\PiAndroidTemp\workspaces\DS5-2c1ac9e16e347716\work\repack\baseline-reproduction\pi.tgz")
b = Path(r"D:\PiAndroidTemp\workspaces\DS5-2c1ac9e16e347716\source\app\assets\engine\pi.tgz")
def meta(m):
    return {"name": m.name, "size": m.size, "mode": m.mode, "mtime": m.mtime, "type": m.type,
            "uid": m.uid, "gid": m.gid, "uname": m.uname, "gname": m.gname,
            "pax": m.pax_headers, "linkname": m.linkname}
with tarfile.open(a) as ta, tarfile.open(b) as tb:
    ma, mb = ta.getmembers(), tb.getmembers()
    print("member counts", len(ma), len(mb))
    diffs = []
    for i, (x, y) in enumerate(zip(ma, mb)):
        dx, dy = meta(x), meta(y)
        if dx != dy:
            d = {k: (dx[k], dy[k]) for k in dx if dx[k] != dy[k]}
            diffs.append((i, x.name, d))
    print("metadata diffs:", len(diffs))
    for i, name, d in diffs[:15]:
        print(i, name, json.dumps(d, default=str)[:400])
    if len(ma) != len(mb):
        print("names-only extra:", [m.name for m in ma[len(mb):]][:5], [m.name for m in mb[len(ma):]][:5])
    # content diffs
    cd = []
    for i,(x,y) in enumerate(zip(ma,mb)):
        if x.isfile() and y.isfile():
            da = ta.extractfile(x).read(); db = tb.extractfile(y).read()
            if da != db: cd.append((i, x.name, len(da), len(db)))
    print("content diffs:", len(cd))
    for c in cd[:10]: print(c)
