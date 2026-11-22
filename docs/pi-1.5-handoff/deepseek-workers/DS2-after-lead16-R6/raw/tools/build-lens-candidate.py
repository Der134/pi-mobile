#!/usr/bin/env python
"""P3/P4/P5: build the candidate lens asset (unified package/ top level + notices).

Inputs (all read-only):
  * work/lens-source/package/**            fixed lens tree extracted from FINAL16 asset
  * src/app/assets/engine/lens-assets.tgz  fixed FINAL16 lens archive (v2)
  * src/app/assets/engine/lens-assets-manifest.json
  * R2 deliverable checks/GRAMMAR-MAPPING-R2.json + LICENSE-TEXTS-R2.json + docs/notices/

Output (candidate only, shared asset bytes untouched):
  work/candidate-lens/lens-assets.tgz
  work/candidate-lens/lens-assets-manifest.json
  work/candidate-lens/GRAMMAR-NOTICE-MAP.json
  checks/P3-candidate-lens.json

Contract fixed here: every tar member lives under the single top-level ``package/``
directory (EngineAssetTransaction._extract strips exactly one segment and rejects
mixed top levels), modes are preserved as 0o644, no directory/link members are added,
the archive is deterministic (mtime 0, uid/gid 0), and the manifest version is bumped
2 -> 3 while the engine assetVersion 16 / pi+npm archives stay byte-identical.
"""
import hashlib
import io
import json
import os
import sys
import tarfile
from collections import Counter

ROOT = os.path.dirname(os.path.abspath(__file__))
LENS_TREE = os.path.join(ROOT, "work", "lens-source", "package")
SRC_TGZ = os.path.join(ROOT, "src", "app", "assets", "engine", "lens-assets.tgz")
SRC_MANIFEST = os.path.join(ROOT, "src", "app", "assets", "engine", "lens-assets-manifest.json")
R2 = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-after-lead16-R2"
MAPPING = os.path.join(R2, "checks", "GRAMMAR-MAPPING-R2.json")
LICENSES = os.path.join(R2, "checks", "LICENSE-TEXTS-R2.json")
NOTICES = os.path.join(R2, "docs", "notices")
OUT_DIR = os.path.join(ROOT, "work", "candidate-lens")
OUT = os.path.join(ROOT, "checks", "P3-candidate-lens.json")
NEW_VERSION = 3


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def walk_tree(text_files):
    inv = {}
    for base, _dirs, files in os.walk(LENS_TREE):
        for name in files:
            path = os.path.join(base, name)
            rel = os.path.relpath(path, LENS_TREE).replace(os.sep, "/")
            inv[rel] = path
    return inv


def main():
    problems = []
    out = {"problems": problems}
    with open(SRC_MANIFEST, "r", encoding="utf-8") as f:
        source_manifest = json.load(f)
    source_files = source_manifest["files"]
    out["sourceManifest"] = {
        "version": source_manifest.get("version"),
        "files": len(source_files),
        "sha256": sha256_file(SRC_MANIFEST),
        "archiveSha256": source_manifest.get("archiveSha256"),
        "nativeSha256": source_manifest.get("nativeSha256"),
        "piLensVersion": source_manifest.get("piLensVersion"),
    }
    # 1. fixed tree inventory (must equal the 1678 fixed members except the JS patch)
    tree = walk_tree(None)
    tree_hashes = {rel: sha256_file(path) for rel, path in tree.items()}
    if len(tree) != len(source_files):
        problems.append("tree-file-count %d != manifest %d" % (len(tree), len(source_files)))
    drifted = [rel for rel in source_files if tree_hashes.get(rel) != source_files[rel]]
    if drifted:
        out["driftedFromSourceManifest"] = drifted
    expected_drift = ["npm/node_modules/pi-lens/dist/index.js"]
    unexpected = [r for r in drifted if r not in expected_drift]
    if unexpected:
        problems.append("unexpected-drift: " + ",".join(unexpected[:5]))
    extra = [rel for rel in tree_hashes if rel not in source_files]
    # extra files are the 13 notices we are about to add; at this point none expected
    if extra:
        problems.append("extra-tree-files: " + ",".join(extra[:5]))
    js = os.path.join(LENS_TREE, "npm", "node_modules", "pi-lens", "dist", "index.js")
    with open(js, "rb") as f:
        js_bytes = f.read()
    out["jsPatchInTree"] = b"found in managed tools dir" in js_bytes and b"discoverManagedTool(\"ast-grep\")" in js_bytes
    if not out["jsPatchInTree"]:
        problems.append("lens tree does not contain the SgRunner managed-tools patch")

    # 2. notice plan for the 13 grammar paths without a shipped notice
    with open(MAPPING, "r", encoding="utf-8") as f:
        mapping = json.load(f)
    with open(LICENSES, "r", encoding="utf-8") as f:
        licenses = json.load(f)
    by_sha = {}
    for entry in licenses["files"]:
        by_sha[entry["sha256"]] = entry
    by_sha[licenses["cue"]["sha256"]] = {"file": "cue@dd7b90e0770ff18070c515937ba3c3d6d93db00e-LICENSE",
                                         "sha256": licenses["cue"]["sha256"],
                                         "bytes": licenses["cue"]["bytes"]}
    new_files = {}
    notice_rows = []
    for entry in mapping["files"]:
        dist = entry["distPath"]
        wasm = dist.rsplit("/", 1)[-1]
        src = entry.get("source") or {}
        lic_sha = src.get("upstreamLicenseSha256")
        if entry.get("shippedNotice"):
            notice_path = entry["shippedNotice"]
            notice_rows.append({
                "wasm": wasm, "distPath": dist, "group": entry["group"],
                "sourcePackage": src.get("package") or src.get("repo"),
                "sourceVersion": src.get("version"),
                "sourceCommit": src.get("commit"),
                "wasmSha256": source_files[dist],
                "shippedNotice": notice_path,
                "noticeSha256": source_files.get(notice_path),
                "noticeOrigin": "already-shipped-in-fixed-asset",
                "covered": notice_path in source_files,
            })
            continue
        if lic_sha is None and entry["group"] == "vendored":
            lic_sha = licenses["cue"]["sha256"]
        lic = by_sha.get(lic_sha)
        if lic is None:
            problems.append("no license text for " + wasm)
            continue
        src_path = os.path.join(NOTICES, lic["file"])
        with open(src_path, "rb") as f:
            text = f.read()
        got = sha256_bytes(text)
        if got != lic_sha:
            problems.append("license-byte-mismatch: " + lic["file"])
        notice_name = "notices/" + wasm + ".LICENSE"
        new_files[notice_name] = text
        notice_rows.append({
            "wasm": wasm, "distPath": dist, "group": entry["group"],
            "sourcePackage": src.get("package") or src.get("repo") or "vendor",
            "sourceVersion": src.get("version"),
            "sourceCommit": src.get("commit") or mapping.get("lockSource", {}).get("commit"),
            "wasmSha256": source_files.get(dist),
            "noticeMember": notice_name,
            "noticeLicenseFile": lic["file"],
            "noticeSha256": got,
            "upstreamLicenseSha256": lic_sha,
            "noticeOrigin": "added-from-R2-archived-upstream-text",
            "covered": True,
        })
    added = [r for r in notice_rows if r["noticeOrigin"] != "already-shipped-in-fixed-asset"]
    out["noticeRows"] = notice_rows
    out["summary"] = {
        "distPaths": len(notice_rows),
        "shipped": len(notice_rows) - len(added),
        "added": len(added),
        "covered": sum(1 for r in notice_rows if r["covered"]),
    }
    if out["summary"]["distPaths"] != 18:
        problems.append("dist-path-count != 18")
    if len(added) != 13:
        problems.append("added-notice-count %d != 13" % len(added))
    if out["summary"]["covered"] != 18:
        problems.append("notice coverage != 18")
    # unique notice relative paths (tsx/typescript may share text but each wasm has its own member)
    if len({r.get("noticeMember") for r in added}) != 13:
        problems.append("notice member names not unique")

    # 3. write notices into candidate tree + final files map
    os.makedirs(os.path.join(LENS_TREE, "notices"), exist_ok=True)
    final_map = {}
    for rel, path in tree.items():
        final_map[rel] = sha256_file(path)
    for rel, data in new_files.items():
        dest = os.path.join(LENS_TREE, rel.replace("/", os.sep))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f:
            f.write(data)
        final_map[rel] = sha256_bytes(data)
    out["members"] = len(final_map)
    mode = {rel: 0o644 for rel in final_map}
    out["modes"] = sorted(set(oct(m) for m in mode.values()))

    # 4. deterministic archive with a single package/ top-level
    os.makedirs(OUT_DIR, exist_ok=True)
    tgz_path = os.path.join(OUT_DIR, "lens-assets.tgz")
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.GNU_FORMAT) as tf:
        for rel in sorted(final_map):
            path = os.path.join(LENS_TREE, rel.replace("/", os.sep))
            with open(path, "rb") as f:
                data = f.read()
            if sha256_bytes(data) != final_map[rel]:
                problems.append("member-changed-during-build: " + rel)
            info = tarfile.TarInfo("package/" + rel)
            info.size = len(data)
            info.mtime = 0
            info.mode = 0o644
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            info.type = tarfile.REGTYPE
            tf.addfile(info, io.BytesIO(data))
    tar_bytes = raw.getvalue()
    import gzip
    with open(tgz_path, "wb") as f:
        with gzip.GzipFile(fileobj=f, mode="wb", mtime=0, compresslevel=9) as gz2:
            gz2.write(tar_bytes)
    tgz_sha = sha256_file(tgz_path)
    tgz_bytes = os.path.getsize(tgz_path)

    # 5. manifest vN+1 (reads the *current* source manifest so later rounds bump cleanly)
    NEW_VERSION = int(source_manifest.get("version", 2)) + 1
    new_manifest = dict(source_manifest)
    new_manifest["version"] = NEW_VERSION
    new_manifest["files"] = dict(sorted(final_map.items()))
    new_manifest["archiveSha256"] = tgz_sha
    manifest_path = os.path.join(OUT_DIR, "lens-assets-manifest.json")
    with open(manifest_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(new_manifest, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")

    # 6. re-open the archive and verify every contract element
    verify = {"members": 0, "topLevel": Counter(), "modes": Counter(),
              "links": 0, "dirs": 0, "hashMismatch": [], "missing": []}
    with tarfile.open(tgz_path, "r:gz") as tf:
        for m in tf:
            verify["members"] += 1
            verify["topLevel"][m.name.split("/")[0]] += 1
            verify["modes"][oct(m.mode & 0o777)] += 1
            if m.issym() or m.islnk():
                verify["links"] += 1
            if m.isdir():
                verify["dirs"] += 1
            rel = m.name.split("/", 1)[1] if "/" in m.name else ""
            data = tf.extractfile(m).read()
            if sha256_bytes(data) != final_map.get(rel):
                verify["hashMismatch"].append(m.name)
    if verify["members"] != len(final_map):
        problems.append("archive-member-count-mismatch")
    if dict(verify["topLevel"]) != {"package": len(final_map)}:
        problems.append("archive-top-level-not-unified: " + str(dict(verify["topLevel"])))
    if verify["links"] or verify["dirs"]:
        problems.append("archive-has-link-or-dir-members")
    if set(verify["modes"]) != {"0o644"}:
        problems.append("archive-modes-not-0644: " + str(dict(verify["modes"])))
    if verify["hashMismatch"]:
        problems.append("archive-member-hash-mismatch")
    out["archive"] = {
        "path": tgz_path, "sha256": tgz_sha, "bytes": tgz_bytes,
        "members": verify["members"], "topLevel": dict(verify["topLevel"]),
        "modes": dict(verify["modes"]), "linkMembers": verify["links"],
        "dirMembers": verify["dirs"],
    }
    out["manifest"] = {
        "path": manifest_path,
        "sha256": sha256_file(manifest_path),
        "bytes": os.path.getsize(manifest_path),
        "version": NEW_VERSION,
        "files": len(final_map),
    }
    # 7. mapping artifact for the deliverable
    mapping_out = {
        "classification": "FACT: per-distribution wasm hash -> upstream package/version/commit -> license text -> final notice member",
        "candidateTgzSha256": tgz_sha,
        "candidateManifestSha256": out["manifest"]["sha256"],
        "sourceTgzSha256": out["sourceManifest"]["archiveSha256"],
        "engineAssetVersion": 16,
        "lensManifestVersion": NEW_VERSION,
        "rows": notice_rows,
        "summary": out["summary"],
    }
    map_path = os.path.join(OUT_DIR, "GRAMMAR-NOTICE-MAP.json")
    with open(map_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(mapping_out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    out["mappingPath"] = map_path
    if problems:
        out["problems"] = problems
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({
        "result": OUT,
        "sourceManifest": out["sourceManifest"],
        "jsPatchInTree": out["jsPatchInTree"],
        "summary": out["summary"],
        "archive": out["archive"],
        "manifest": out["manifest"],
        "problems": problems,
    }, ensure_ascii=False, indent=2))
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()
