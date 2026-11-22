import io
import os
import sys
import tarfile

def ar_members(data: bytes):
    if not data.startswith(b"!<arch>\n"):
        raise ValueError("not ar")
    off = 8
    longnames = b""
    while off + 60 <= len(data):
        hdr = data[off:off+60]
        name = hdr[0:16].decode("utf-8", "replace").strip()
        size = int(hdr[48:58].decode("ascii").strip())
        body = data[off+60:off+60+size]
        off += 60 + size + (size & 1)
        if name == "//":
            longnames = body
            continue
        if name.startswith("/") and name[1:].strip().isdigit():
            idx = int(name[1:].strip())
            end = longnames.find(b"/\n", idx)
            name = longnames[idx:end].decode("utf-8", "replace")
        yield name.rstrip("/"), body

def main(deb_path, out_dir):
    raw = open(deb_path, "rb").read()
    data_tar = None
    for name, body in ar_members(raw):
        if name.startswith("data.tar"):
            data_tar = body
            break
    if data_tar is None:
        raise SystemExit(f"no data.tar in {deb_path}")
    tf = tarfile.open(fileobj=io.BytesIO(data_tar), mode="r:*")
    os.makedirs(out_dir, exist_ok=True)
    n = 0
    for m in tf.getmembers():
        if not m.isfile():
            continue
        # Keep the interesting Termux subtree only.
        rel = m.name
        marker = "files/usr/"
        if marker not in rel:
            continue
        rel = rel.split(marker, 1)[1]
        if not (rel.startswith("bin/") or rel.startswith("lib/")):
            continue
        dst = os.path.join(out_dir, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as f:
            f.write(tf.extractfile(m).read())
        n += 1
    print(f"{os.path.basename(deb_path)} -> {out_dir}: {n} files")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
