"""DS3 case A: new-session large on one device (DS6 executes).

Dry run:  python ds3_case_a.py --dry-run --config device-config.json
Run:      python ds3_case_a.py --config device-config.json --tag <unique-tag>

Every send passes device_gate (previous command exit 0 + no open session_id +
exact composer text + fake model + APK sha + foreground package + unique case-id).
"""
import argparse, json, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ds3_device import Device, DeviceError, now  # noqa: E402

CHECKPOINTS = [
    "A1-preflight: serial present, foreground=package, installed APK sha matches config, IME baseline recorded, screenshot size valid",
    "A2-reset: am force-stop + am start, foreground asserted",
    "A3-new-session: no cards, composer empty; tap 新建 if visible, else accept default fresh chat",
    "A4-send: type exact 'C1R2 large', readback exact, gate allows, tap 发送",
    "A5-observation: poll one read at a time until 停止生成 disappears (max 240s)",
    "A6-terminal: three FINAL cards, no 'partial-' text, final assistant text located; classify visible vs scrolled-away",
    "A7-evidence: memory + per-phase timings + raw JSON/XML/screenshots saved",
]

def load_config(path):
    cfg = json.loads(Path(path).read_text(encoding="utf8"))
    for key in ("deviceSerial", "package", "apkSha256", "fakeModel"):
        if not cfg.get(key):
            raise SystemExit("config missing %s" % key)
    return cfg

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=False)
    ap.add_argument("--tag", default="")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if args.dry_run:
        print(json.dumps({"case": "A-new-session-large", "checkpoints": CHECKPOINTS,
                          "sendRule": "device_gate.gate_send before every tap 发送",
                          "forbidden": ["Android BACK keyevent 4", "two concurrent layout dumps"],
                          "evidence": "checks/device-evidence/<tag>/"}, ensure_ascii=False, indent=1))
        return 0
    if not args.config:
        raise SystemExit("--config is required for a real run")
    cfg = load_config(args.config)
    tag = args.tag or ("A-" + time.strftime("%Y%m%d-%H%M%S"))
    root = Path(cfg.get("evidenceRoot", "device-evidence")) / tag
    dev = Device(cfg["deviceSerial"], cfg["package"], root, cfg,
                 Path(cfg.get("gateStateRoot", "gate-state")) / tag)
    result = {"case": "A-new-session-large", "tag": tag, "startedAt": now(), "checkpoints": [],
              "classification": None, "config": cfg}
    def step(name, fn):
        rec = {"name": name, "at": now()}
        try:
            rec["detail"] = fn()
            rec["status"] = "PASS"
        except Exception as exc:  # noqa: BLE001 - record and stop
            rec["status"] = "FAIL"
            rec["error"] = repr(exc)
            result["checkpoints"].append(rec)
            (root / "RESULT.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")
            raise
        result["checkpoints"].append(rec)
        return rec
    try:
        def preflight():
            devices = dev.run("adb-devices", ["devices"]).decode("utf8", "replace")
            if cfg["deviceSerial"] not in devices:
                raise DeviceError("serial %s not in adb devices" % cfg["deviceSerial"])
            dev.assert_foreground("preflight")
            dev.apk_sha_cache = dev.installed_apk_sha()
            if dev.apk_sha_cache != cfg["apkSha256"]:
                raise DeviceError("installed APK sha %s != config %s" % (dev.apk_sha_cache, cfg["apkSha256"]))
            ime = dev.ime_state()
            (root / "IME-BASELINE.txt").write_text(ime + "\n", encoding="utf8", newline="\n")
            shot = dev.screenshot("preflight")
            return {"apkSha256": dev.apk_sha_cache, "ime": ime, "screenshot": shot}
        step("A1-preflight", preflight)

        def reset():
            dev.run("reset-force-stop", ["shell", "am", "force-stop", cfg["package"], ], allow_fail=True)
            dev.run("reset-start", ["shell", "am", "start", "-n", cfg["package"] + "/com.pipocket.pipocket.MainActivity"])
            time.sleep(3.0)
            return {"foreground": dev.assert_foreground("A2-reset")}
        step("A2-reset", reset)

        def new_session():
            snap = dev.snapshot("A3-new-session")
            if any("FINAL-" in t or "partial-" in t for t in snap["texts"]):
                raise DeviceError("existing conversation visible after reset; new session not confirmed")
            buttons = [n for n in dev.layout("A3-buttons")["nodes"]
                       if "CLICKABLE" in (n.get("interactions") or []) and (n.get("content-desc") or n.get("text"))]
            new = [b for b in buttons if (b.get("content-desc") or b.get("text")) in ("新建", "新会话", "新建会话")]
            if new:
                label = new[0].get("content-desc") or new[0].get("text")
                dev.tap_desc("A3-tap-new", label)
                time.sleep(2.0)
                dev.snapshot("A3-after-new")
                return {"branch": "tapped-new", "label": label}
            return {"branch": "default-fresh", "composerText": snap["text"], "modelLabel": snap["modelLabel"]}
        step("A3-new-session", new_session)

        def send_large():
            dev.tap_composer("A4-focus")
            dev.clear_composer("A4-clear")
            dev.type_text("A4-type", "C1R2 large")
            snap = dev.snapshot("A4-readback")
            if snap["text"] != "C1R2 large":
                raise DeviceError("composer readback %r != 'C1R2 large'" % snap["text"])
            entry = dev.send_gated(tag + "-A-large", "C1R2 large", "A4-case")
            return {"gate": entry["result"], "send": entry}
        step("A4-send", send_large)

        def observe():
            timeline = dev.observe("A5-large", max_seconds=240, poll_seconds=5.0)
            return {"polls": len(timeline), "lastStopVisible": timeline[-1]["stopGenerationVisible"] if timeline else None}
        step("A5-observation", observe)

        def terminal():
            snap = dev.snapshot("A6-terminal")
            texts = snap["texts"]
            finals = sorted(l for l in "ABC" if any(("FINAL-%s" % l) in t for t in texts))
            partials = [t for t in texts if "partial-" in t]
            final_line = [t for t in texts if "FINAL large" in t]
            visible = bool(final_line) and snap["stopGenerationVisible"] is False
            classification = None
            if len(finals) == 3 and not partials:
                classification = "COMPLETE_VISIBLE" if visible else "COMPLETE_OFFSCREEN"
            elif snap["stopGenerationVisible"]:
                classification = "STILL_RUNNING"
            else:
                classification = "INCOMPLETE"
            if not visible and classification == "COMPLETE_OFFSCREEN":
                for i in range(8):
                    dev.scroll("A6-scroll-%02d" % i, "down")
                    time.sleep(0.6)
                    snap = dev.snapshot("A6-bottom-%02d" % i)
                    final_line = [t for t in snap["texts"] if "FINAL large" in t]
                    if final_line:
                        classification = "COMPLETE_AFTER_SCROLL"
                        break
            dev.screenshot("A6-final")
            out = {"finals": finals, "partials": partials, "finalLineFound": bool(final_line),
                   "stopVisible": snap["stopGenerationVisible"], "classification": classification}
            result["classification"] = classification
            if classification == "STILL_RUNNING":
                raise DeviceError("large still running after 240s: keep as red, do not retry send")
            if len(finals) != 3:
                raise DeviceError("expected 3 FINAL cards, got %r" % (finals,))
            return out
        step("A6-terminal", terminal)

        def evidence():
            mem = dev.meminfo("A7-mem")
            result["finishedAt"] = now()
            return {"memory": mem}
        step("A7-evidence", evidence)
        result["status"] = "PASS"
    except Exception as exc:  # noqa: BLE001
        result["status"] = "FAIL"
        result["error"] = repr(exc)
    (root / "RESULT.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")
    print(json.dumps({"status": result["status"], "classification": result.get("classification"),
                      "evidence": str(root), "checkpoints": [c["status"] for c in result["checkpoints"]]}, ensure_ascii=False))
    return 0 if result.get("status") == "PASS" else 1

if __name__ == "__main__":
    sys.exit(main())
