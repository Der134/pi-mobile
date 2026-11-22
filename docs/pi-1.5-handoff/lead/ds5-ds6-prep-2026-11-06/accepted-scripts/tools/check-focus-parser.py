"""Exact mCurrentFocus component parsing: real archived sample + collision matrix.

No device access.  The real sample is a byte copy of the archived phone dumpsys
focus line (fixtures/archived-initial-focus.txt); collisions are synthetic text
inputs that a substring match would wrongly accept.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DELIVERY = HERE.parent
sys.path.insert(0, str(HERE))
from ds3r1 import layout as L  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(out_path):
    sample_path = DELIVERY / "fixtures" / "archived-initial-focus.txt"
    sample_text = sample_path.read_text(encoding="utf8")
    parsed = L.parse_current_focus(sample_text)
    real_ok = (len(parsed) == 1 and parsed[0]["package"] == "com.pipocket.pipoc"
               and parsed[0]["activity"] == "com.pipocket.pipocket.MainActivity")
    target = "com.pipocket.pipoc.debug"
    cases = [
        ("exact", "mCurrentFocus=Window{38dbb86 u0 %s/com.pipocket.pipocket.MainActivity}" % target,
         [target]),
        ("same-prefix-other-package",
         "mCurrentFocus=Window{1 u0 %s.helper/com.helper.MainActivity}" % target, []),
        ("same-suffix-other-package",
         "mCurrentFocus=Window{1 u0 %s2/com.pipocket.pipocket.MainActivity}" % target, []),
        ("lock-screen", "mCurrentFocus=Window{1 u0 com.android.systemui/"
                        "com.android.systemui.statusbar.phone.KeyguardStatusBarView}", []),
        ("null", "mCurrentFocus=null", []),
        ("multiple", "mCurrentFocus=Window{1 u0 %s/com.pipocket.pipocket.MainActivity}\n"
                     "mCurrentFocus=Window{2 u0 com.android.systemui/com.android.systemui.StatusBar}"
                     % target, [target, "com.android.systemui"]),
    ]
    collisions = []
    for name, text, expected in cases:
        try:
            items = L.parse_current_focus(text)
            packages = [item["package"] for item in items]
            accepted_as_target = len(packages) == 1 and packages[0] == target
            outcome = {"parsed": packages, "expected": expected,
                       "acceptedAsTarget": accepted_as_target,
                       "ok": accepted_as_target if name == "exact" else not accepted_as_target}
        except L.LayoutInvalid as exc:
            outcome = {"parsed": None, "expected": expected, "ok": True, "error": str(exc)}
        collisions.append({"case": name, **outcome})
    unparsable = {"case": "unparsable", "input": "mCurrentFocus=Window{abc}"}
    try:
        L.parse_current_focus(unparsable["input"])
        unparsable["ok"] = False
        unparsable["error"] = "parser accepted an unparsable component"
    except L.LayoutInvalid:
        unparsable["ok"] = True
    collisions.append(unparsable)
    rejected = []
    for case in collisions:
        packages = case.get("parsed") or []
        accepted = len(packages) == 1 and packages[0] == target
        if case["case"] != "exact":
            rejected.append({"case": case["case"], "acceptedAsTarget": accepted, "ok": not accepted})
    out = {"scope": "FACT: exact package/activity parsing; real archived dumpsys sample; no device access",
           "sample": str(sample_path), "sampleSha256": sha(sample_path),
           "sampleText": sample_text.strip(), "realSampleParsed": parsed,
           "realSampleOk": real_ok, "collisions": collisions,
           "collisionRejections": rejected,
           "substringWouldAccept": ["same-prefix-other-package", "same-suffix-other-package"],
           "pass": real_ok and all(c["ok"] for c in collisions) and all(r["ok"] for r in rejected)}
    Path(out_path).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps({"pass": out["pass"], "realSampleOk": real_ok,
                      "rejected": [r["case"] for r in rejected]}, ensure_ascii=False))
    return 0 if out["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
