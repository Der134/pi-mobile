"""Read-only audit of R6 seal, parent delta and selected raw evidence."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
R6 = BASE / "deepseek-workers/DS2-after-lead16-R6"
R5 = BASE / "deepseek-workers/DS2-after-lead16-R4"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def verify(root):
    raw = (root / "SHA256.json").read_bytes()
    manifest = json.loads(raw)
    files = manifest["files"]
    actual = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    reads = []
    for _ in range(2):
        errors = []
        for name, info in files.items():
            path = root / name
            if not path.is_file():
                errors.append({"path": name, "error": "missing"})
            elif path.stat().st_size != info["bytes"] or sha(path) != info["sha256"]:
                errors.append({"path": name, "error": "size/hash mismatch"})
        reads.append({"matched": len(files) - len(errors), "errors": errors})
    return {"root": str(root), "manifestSha256": hashlib.sha256(raw).hexdigest(), "manifestStable": raw == (root / "SHA256.json").read_bytes(), "listed": len(files), "actual": len(actual), "extras": sorted(actual - set(files) - {"SHA256.json"}), "reads": reads}


result = {"scope": "read-only receipt review; no device, product execution, cleanup or acceptance of functionality", "R6": verify(R6), "parentR5": verify(R5)}
parent, child = read(R5 / "SHA256.json")["files"], read(R6 / "SHA256.json")["files"]
added = sorted(set(child) - set(parent))
removed = sorted(set(parent) - set(child))
changed = sorted(k for k in set(parent) & set(child) if parent[k] != child[k])
delta = read(R6 / "DELTA-R6.json")
discrepancies = []
for kind, expected in (("added", added), ("changed", changed), ("removed", removed)):
    rows = delta[kind]
    listed = sorted(row["path"] if isinstance(row, dict) else row for row in rows)
    if listed != expected:
        discrepancies.append({"kind": kind, "declaredPaths": listed, "actualPaths": expected})
    for row in rows:
        if not isinstance(row, dict):
            continue
        name = row["path"]
        for field, value in row.items():
            if field in ("afterSha256", "afterBytes", "bytes") and name in child:
                target = child[name]["sha256" if field == "afterSha256" else "bytes"]
                if value != target:
                    discrepancies.append({"path": name, "field": field, "declared": value, "actual": target, "selfReference": name == "DELTA-R6.json"})
            if field in ("beforeSha256", "beforeBytes") and name in parent:
                target = parent[name]["sha256" if field == "beforeSha256" else "bytes"]
                if value != target:
                    discrepancies.append({"path": name, "field": field, "declared": value, "actual": target})
result["delta"] = {"parentHashMatches": delta["parent"]["manifestSha256"] == result["parentR5"]["manifestSha256"], "added": len(added), "changed": len(changed), "removed": len(removed), "unchanged": len(set(parent) & set(child)) - len(changed), "changedPaths": changed, "discrepancies": discrepancies}
result["assets"] = {name: {"sha256": sha(R6 / name), "sameAsParent": child[name] == parent.get(name)} for name in ("artifacts/lens-assets.tgz", "artifacts/lens-assets-manifest.json", "artifacts/pipocket-ds2r4-debug.apk")}
events = R6 / "raw/device/events-20261106T184742.jsonl"
rows = [json.loads(line) for line in events.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
result["remainingEvents"] = {"path": str(events), "bytes": events.stat().st_size, "sha256": sha(events), "lines": len(rows), "topTypes": [row.get("type") for row in rows], "toolResultTextOccurrences": events.read_text().count('tool_result'), "rows": rows}
result["status"] = read(R6 / "checks/R6-STATUS-D1-D8.json")
result["tempPathExistsAtReview"] = Path("D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9").exists()
result["notVerified"] = ["product patch correctness", "12 successful tools' complete raw request/response matrix", "lost late-success raw event recovery", "device state", "App lifecycle cause", "source/assets/APK freeze approval", "cleanup eligibility"]
(HERE / "VERIFICATION.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"R6": result["R6"], "parentR5": result["parentR5"], "delta": result["delta"], "eventBytes": result["remainingEvents"]["bytes"], "eventToolResults": result["remainingEvents"]["toolResultTextOccurrences"]}, ensure_ascii=False))
