#!/usr/bin/env python3
"""Generate RFC patches for the leader. Nothing here is applied to the candidate source.

1. product-rfc-staged-extract-flush.patch : stop fsyncing every staged file during the
   engine bundle unpack (all commit-point flushes stay). Byte-exact, CRLF preserved.
2. tests-rfc-first-save-budget.patch / tests-rfc-closeout-first-save-budget.patch :
   give only the cases that really unpack the frozen asset16 bundle a measured budget.

The leader accepts or rejects; this worker does not recolour the original 120 s red.
argv: <tempRoot> <deliveryDir>
"""
import difflib, hashlib, json, os, sys, datetime

T = sys.argv[1]; OUT = sys.argv[2]
SRC = os.path.join(T, "repo")
CRLF = "\r\n"
D = "$" + "{"          # dart interpolation marker, built without a literal sequence
Q = "$"                # plain dart interpolation ($kind, $name)

def rb(p):
    with open(p, "rb") as f:
        return f.read()

def wb(p, b):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(b)

def diff(an, ab, bn, bb):
    a = ab.decode("utf-8").splitlines(keepends=True)
    b = bb.decode("utf-8").splitlines(keepends=True)
    return "".join(difflib.unified_diff(a, b, fromfile=an, tofile=bn, n=3)).encode("utf-8")

def crlf(lines):
    return CRLF.join(lines) + CRLF


def lf(lines):
    return "\n".join(lines) + "\n"


def ending(raw):
    return "CRLF" if "\r\n" in raw else "LF"

report = {"generatedAt": datetime.datetime.now().astimezone().isoformat(),
          "status": "RFC ONLY - not applied, original 120 s red kept"}

# ---- RFC 1: staged extraction flush ----------------------------------
rel1 = os.path.join("app", "lib", "engine_asset_transaction.dart")
o1 = rb(os.path.join(SRC, rel1)).decode("utf-8")
old_head = crlf(["    List<String> requiredPaths, {", "    void Function(int)? onProgress,",
                 "  }) async {"])
new_head = crlf(["    List<String> requiredPaths, {", "    void Function(int)? onProgress,",
                 "    bool flushStagedFiles = true,", "  }) async {"])
assert o1.count(old_head) == 1
t = o1.replace(old_head, new_head)
old_w = "      await file.writeAsBytes(entry.content as List<int>, flush: true);" + CRLF
new_w = crlf([
    "      // RFC (DS1-after-lead16): a staged tree is invisible to every reader until the",
    "      // directory rename and the active-marker commit, and both of those keep their",
    "      // own flush. Per-file fsync here is the measured bulk of the first-save cost",
    "      // (~2.6 ms/file, about half of the whole asset16 unpack on this host).",
    "      await file.writeAsBytes(entry.content as List<int>, flush: flushStagedFiles);"])
assert t.count(old_w) == 1
t = t.replace(old_w, new_w)
old_call = crlf(["        await _extract(", "          Directory('" + D + "stage.path}/pi-apk'),",
                 "          piTgz,", "          assetVersion,", "          piRequired,",
                 "          onProgress: onPiProgress,", "        );",
                 "        await _extract(", "          Directory('" + D + "stage.path}/npm'),",
                 "          npmTgz,", "          assetVersion,", "          npmRequired,",
                 "        );"])
new_call = (old_call
            .replace(crlf(["          onProgress: onPiProgress,", "        );"]),
                     crlf(["          onProgress: onPiProgress,",
                           "          flushStagedFiles: false,", "        );"]))
            .replace(crlf(["          npmRequired,", "        );"]),
                     crlf(["          npmRequired,", "          flushStagedFiles: false,",
                           "        );"])))
assert t.count(old_call) == 1, "installBundle extract calls not matched"
t = t.replace(old_call, new_call)
m1 = t.encode("utf-8")
p1 = diff("a/app/lib/engine_asset_transaction.dart", o1.encode("utf-8"),
          "b/app/lib/engine_asset_transaction.dart", m1)
wb(os.path.join(OUT, "patches", "product-rfc-staged-extract-flush.patch"), p1)
report["rfc1_product_flush"] = {
  "patch": "patches/product-rfc-staged-extract-flush.patch",
  "file": "app/lib/engine_asset_transaction.dart",
  "beforeSha256": hashlib.sha256(o1.encode()).hexdigest(),
  "afterSha256": hashlib.sha256(m1).hexdigest(),
  "patchSha256": hashlib.sha256(p1).hexdigest(),
  "appliedToCandidate": False,
  "leaderDecisionNeeded": "does the product accept a smaller staged-fsync durability window",
}

# ---- RFC 2: ds1_r2 fresh-case budget ---------------------------------
rel2 = os.path.join("app", "test", "host", "ds1_r2_exception_host.dart")
o2 = rb(os.path.join(SRC, rel2)).decode("utf-8")
old_block = crlf(["  for (final c in cases) {", "    final name = c['name'] as String;",
                  "    final kind = c['kind'] as String;",
                  "    test('" + Q + "kind case " + Q + "name keeps the common settings lock contract', () async {"])
assert o2.count(old_block) == 1, o2.count(old_block)
new_block = crlf([
    "  for (final c in cases) {",
    "    final name = c['name'] as String;",
    "    final kind = c['kind'] as String;",
    "    // RFC (DS1-after-lead16): the fresh path performs the real asset16 unpack",
    "    // (21,951 files / 356 MB): measured 90 s warm and >120 s cold on this host, so a",
    "    // flat 120 s gate sits inside the cache-noise band. Only the unpacking case gets a",
    "    // measured budget; every held-lock case keeps the original 120 s.",
    "    final budget = kind == 'fresh'",
    "        ? const Timeout(Duration(seconds: 240))",
    "        : const Timeout(Duration(seconds: 120));",
    "    test('" + Q + "kind case " + Q + "name keeps the common settings lock contract', () async {"])
t2 = o2.replace(old_block, new_block).replace(
    "    }, timeout: const Timeout(Duration(seconds: 120)));" + CRLF,
    "    }, timeout: budget);" + CRLF)
assert t2 != o2, "r2 gate not applied"
p2 = diff("a/app/test/host/ds1_r2_exception_host.dart", o2.encode("utf-8"),
          "b/app/test/host/ds1_r2_exception_host.dart", t2.encode("utf-8"))
wb(os.path.join(OUT, "patches", "tests-rfc-first-save-budget.patch"), p2)
report["rfc2_r2_fresh_budget"] = {
  "patch": "patches/tests-rfc-first-save-budget.patch",
  "file": "app/test/host/ds1_r2_exception_host.dart",
  "beforeSha256": hashlib.sha256(o2.encode()).hexdigest(),
  "afterSha256": hashlib.sha256(t2.encode()).hexdigest(),
  "patchSha256": hashlib.sha256(p2).hexdigest(), "appliedToCandidate": False,
}

# ---- RFC 3: closeout first-save budget -------------------------------
rel3 = os.path.join("app", "test", "host", "leader_settings_closeout_test.dart")
o3 = rb(os.path.join(SRC, rel3)).decode("utf-8")
E3 = "\r\n" if "\r\n" in o3 else "\n"
def j3(lines):
    return E3.join(lines) + E3
gate = j3(["  }, timeout: const Timeout(Duration(seconds: 120)));"])
assert o3.count(gate) == 1, (o3.count(gate), E3)
t3 = o3.replace(gate, j3([
    "  // RFC (DS1-after-lead16): this case performs the real asset16 unpack; same",
    "  // measured budget reasoning as the r2 fresh case. Not applied by the worker.",
    "  }, timeout: const Timeout(Duration(seconds: 240));"]))
p3 = diff("a/app/test/host/leader_settings_closeout_test.dart", o3.encode("utf-8"),
          "b/app/test/host/leader_settings_closeout_test.dart", t3.encode("utf-8"))
wb(os.path.join(OUT, "patches", "tests-rfc-closeout-first-save-budget.patch"), p3)
report["rfc3_closeout_budget"] = {
  "patch": "patches/tests-rfc-closeout-first-save-budget.patch",
  "file": "app/test/host/leader_settings_closeout_test.dart",
  "beforeSha256": hashlib.sha256(o3.encode()).hexdigest(),
  "afterSha256": hashlib.sha256(t3.encode()).hexdigest(),
  "patchSha256": hashlib.sha256(p3).hexdigest(), "appliedToCandidate": False,
}
json.dump(report, open(os.path.join(OUT, "patches", "RFC-PATCHES.json"), "w", encoding="utf-8"),
          indent=2, ensure_ascii=False)
print(json.dumps(report, indent=2, ensure_ascii=False))
