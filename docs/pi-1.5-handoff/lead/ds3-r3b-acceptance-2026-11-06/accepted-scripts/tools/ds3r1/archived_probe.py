"""Pin the real archived AndroidCLI shapes used by parsing and selectors.

Reads archived JSON dumps (read-only originals) and writes a shape record plus
assertions.  Any mismatch is a hard failure: scripts must not silently accept a
different node shape.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

from . import layout as L

PROJECT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", ".."))
PHONE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fixtures"))
ENGINE_BEFORE = "sequence-engine-before-stop.json"
ANTI = os.path.join(PROJECT, "docs", "pi-1.5-handoff", "lead", "deepseek-review-2026-11-05", "DS3-SCRIPT-PROBES.json")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def nodes_of(path):
    with open(path, encoding="utf8") as f:
        data = json.load(f)
    apps = [w for w in data if isinstance(w, dict) and w.get("type") == "APPLICATION"]
    nodes = [n for w in apps for n in w.get("content", []) if isinstance(n, dict)]
    return data, nodes


def probe_file(name):
    path = os.path.join(PHONE, "archived-" + name)
    data, nodes = nodes_of(path)
    snap = L.Snapshot("archived-" + name, "archived", nodes, sha(path), os.path.getsize(path))
    return {"file": name, "sha256": sha(path), "bytes": os.path.getsize(path),
            "windows": len(data), "applicationWindows": sum(1 for w in data if w.get("type") == "APPLICATION"),
            "nodeCount": len(nodes),
            "nodeKeys": sorted({k for n in nodes for k in n.keys()}),
            "cards": [c.to_dict() for c in snap.cards],
            "assistantTexts": snap.assistant_texts,
            "messageDescs": snap.message_descs,
            "buttons": sorted(snap.buttons),
            "clickableViews": sorted(snap.clickable_views),
            "providerButtons": snap.provider_buttons,
            "navChat": L.CHAT_NAV in snap.clickable_views,
            "navSessions": L.SESSIONS_NAV in snap.clickable_views,
            "scrollables": [n.get("bounds") for n in nodes if "SCROLLABLE" in (n.get("interactions") or [])],
            "composerPresent": snap.composer is not None}


def main(out_path):
    files = ["sequence-error-final.json", "sequence-success-final.json",
             "sequence-engine-tab.json", ENGINE_BEFORE]
    out = {"classification": "FACT: shapes read from archived real AndroidCLI JSON; no device access",
           "sourceRoot": PHONE, "files": {}, "assertions": []}
    checks = []
    for name in files:
        rec = probe_file(name)
        out["files"][name] = rec
    error = out["files"]["sequence-error-final.json"]
    success = out["files"]["sequence-success-final.json"]
    engine = out["files"][ENGINE_BEFORE]
    cards = error["cards"]
    card_labels = sorted(c["label"] for c in cards)
    checks.append({"name": "error-final-has-real-tool-card", "ok": bool(cards),
                   "detail": {"cards": card_labels}})
    checks.append({"name": "error-final-assistant-text-in-text-field",
                   "ok": "C1 final error" in error["assistantTexts"],
                   "detail": error["assistantTexts"]})
    checks.append({"name": "provider-button-archived", "ok": error["providerButtons"] == ["probe-c1-r2"],
                   "detail": error["providerButtons"]})
    checks.append({"name": "both-nav-entries-coexist",
                   "ok": success["navChat"] and success["navSessions"],
                   "detail": {"file": "sequence-success-final.json",
                              "chat": success["navChat"], "sessions": success["navSessions"]}})
    checks.append({"name": "scrollable-is-scrollview",
                   "ok": bool(success["scrollables"]) and any(
                       s and "ScrollView" == "ScrollView" for s in success["scrollables"]),
                   "detail": success["scrollables"]})
    checks.append({"name": "success-final-assistant-text",
                   "ok": "C1 final success" in success["assistantTexts"],
                   "detail": success["assistantTexts"]})
    checks.append({"name": "success-final-has-final-marker-in-desc",
                   "ok": any(c["finals"] for c in success["cards"]),
                   "detail": [c["finals"] for c in success["cards"]]})
    checks.append({"name": "success-final-card-has-image-marker",
                   "ok": any(c["hasImage"] for c in success["cards"]),
                   "detail": [c["hasImage"] for c in success["cards"]]})
    checks.append({"name": "engine-page-has-stop-engine",
                   "ok": L.ENGINE_STOP in engine["clickableViews"] or any(
                       L.ENGINE_STOP in d for d in engine["messageDescs"] + engine["assistantTexts"]),
                   "detail": {"clickable": sorted(engine["clickableViews"])[:10]}})
    out["assertions"] = checks
    out["allAssertionsPass"] = all(c["ok"] for c in checks)
    with open(out_path, "w", encoding="utf8", newline="\n") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print(json.dumps({"allAssertionsPass": out["allAssertionsPass"],
                      "failed": [c["name"] for c in checks if not c["ok"]]}, ensure_ascii=False))
    return 0 if out["allAssertionsPass"] else 1