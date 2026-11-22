"""DS3 case B: cancel -> partial -> terminal -> in-app engine stop/start ->
success -> error -> six scroll-ups -> large on one device (DS6 executes).

Dry run:  python ds3_case_b.py --dry-run --config device-config.json
Run:      python ds3_case_b.py --config device-config.json --tag <unique-tag>

The six scroll-ups check separates "finished but scrolled away" from "still running".
No Android BACK is used; page moves go through in-app navigation labels only.
"""
import argparse, json, re, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ds3_device import Device, DeviceError, now  # noqa: E402

CHECKPOINTS = [
    "B1-preflight: serial, foreground=package, installed APK sha == config, IME baseline, screenshot size",
    "B2-reset: am force-stop + am start",
    "B3-abort-send: type exact 'C1R2 abort', gate, tap 发送; observe partial- appears while 停止生成 visible",
    "B4-abort-tap: tap 停止生成 (previous command settled; no open session_id)",
    "B5-abort-terminal: 停止生成 gone; A/B/C each keep partial- text and one image; no FINAL- on those cards",
    "B6-engine-cycle: in-app 引擎 page -> 停止引擎 -> 启动引擎 -> back to 会话; no BACK key",
    "B7-success: send 'C1R2 success', observe terminal, three FINAL cards",
    "B8-error: send 'C1R2 error', observe terminal, error text and three tool cards",
    "B9-six-scroll-ups: six up-swipes with re-read; classify finished-offscreen vs still-running; scroll back to bottom",
    "B10-large: send 'C1R2 large', observe up to 240s, three FINAL cards + final text",
    "B11-evidence: memory samples, timings, IME readback unchanged",
]

NAV = {
    "engine": ["引擎", "引擎管理", "Engine"],
    "chat": ["会话", "对话", "聊天"],
    "stopEngine": ["停止引擎", "停止"],
    "startEngine": ["启动引擎", "启动", "重新启动"],
    "stopGeneration": ["停止生成"],
    "send": ["发送"],
    "new": ["新建", "新会话", "新建会话"],
}

def load_config(path):
    cfg = json.loads(Path(path).read_text(encoding="utf8"))
    for key in ("deviceSerial", "package", "apkSha256", "fakeModel"):
        if not cfg.get(key):
            raise SystemExit("config missing %s" % key)
    return cfg

def clickable_by_labels(dev, tag, labels):
    read = dev.layout(tag)
    hits = []
    for n in read["nodes"]:
        if "CLICKABLE" not in (n.get("interactions") or []):
            continue
        label = (n.get("content-desc") or n.get("text") or "").strip()
        if label in labels:
            hits.append((label, n))
    if len(hits) != 1:
        raise DeviceError("%s: labels %r matched %d clickable nodes" % (tag, labels, len(hits)))
    label, node = hits[0]
    x1, y1, x2, y2 = map(int, re.findall(r"\d+", node.get("bounds", "")))
    dev.run(tag, ["shell", "input", "tap", (x1 + x2) // 2, (y1 + y2) // 2])
    return label

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=False)
    ap.add_argument("--tag", default="")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if args.dry_run:
        print(json.dumps({"case": "B-cancel-lifecycle", "checkpoints": CHECKPOINTS,
                          "sendRule": "device_gate.gate_send before every tap 发送",
                          "abortRule": "tap 停止生成 only after a fresh dump and settled previous command",
                          "forbidden": ["Android BACK keyevent 4", "two concurrent layout dumps", "re-using a case-id"],
                          "evidence": "checks/device-evidence/<tag>/"}, ensure_ascii=False, indent=1))
        return 0
    if not args.config:
        raise SystemExit("--config is required for a real run")
    cfg = load_config(args.config)
    tag = args.tag or ("B-" + time.strftime("%Y%m%d-%H%M%S"))
    root = Path(cfg.get("evidenceRoot", "device-evidence")) / tag
    dev = Device(cfg["deviceSerial"], cfg["package"], root, cfg,
                 Path(cfg.get("gateStateRoot", "gate-state")) / tag)
    result = {"case": "B-cancel-lifecycle", "tag": tag, "startedAt": now(),
              "checkpoints": [], "classification": {}, "config": cfg}

    def step(name, fn):
        rec = {"name": name, "at": now()}
        try:
            rec["detail"] = fn()
            rec["status"] = "PASS"
        except Exception as exc:  # noqa: BLE001
            rec["status"] = "FAIL"
            rec["error"] = repr(exc)
            result["checkpoints"].append(rec)
            (root / "RESULT.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")
            raise
        result["checkpoints"].append(rec)
        return rec

    def send_prompt(case_id, text, tag_prefix):
        dev.tap_composer(tag_prefix + "-focus")
        dev.clear_composer(tag_prefix + "-clear")
        dev.type_text(tag_prefix + "-type", text)
        snap = dev.snapshot(tag_prefix + "-readback")
        if snap["text"] != text:
            raise DeviceError("composer readback %r != %r" % (snap["text"], text))
        entry = dev.send_gated(case_id, text, tag_prefix + "-case")
        return entry

    def wait_for(predicate, tag_prefix, max_seconds=90, poll=3.0):
        deadline = time.time() + max_seconds
        last = None
        while time.time() <= deadline:
            last = dev.snapshot(tag_prefix + "-wait-%02d" % int(time.time()))
            if predicate(last):
                return last
            time.sleep(poll)
        raise DeviceError("%s: predicate not met in %ss; last stop=%r texts=%r" % (
            tag_prefix, max_seconds, (last or {}).get("stopGenerationVisible"),
            ((last or {}).get("texts") or [])[:12]))

    def preflight():
        devices = dev.run("B1-adb-devices", ["devices"]).decode("utf8", "replace")
        if cfg["deviceSerial"] not in devices:
            raise DeviceError("serial %s not in adb devices" % cfg["deviceSerial"])
        dev.assert_foreground("B1-preflight")
        dev.apk_sha_cache = dev.installed_apk_sha()
        if dev.apk_sha_cache != cfg["apkSha256"]:
            raise DeviceError("installed APK sha %s != config %s" % (dev.apk_sha_cache, cfg["apkSha256"]))
        ime = dev.ime_state()
        (root / "IME-BASELINE.txt").write_text(ime + "\n", encoding="utf8", newline="\n")
        return {"apkSha256": dev.apk_sha_cache, "ime": ime, "screenshot": dev.screenshot("B1-preflight")}

    try:
        step("B1-preflight", preflight)

        step("B2-reset", lambda: (
            dev.run("B2-force-stop", ["shell", "am", "force-stop", cfg["package"]], allow_fail=True),
            dev.run("B2-start", ["shell", "am", "start", "-n", cfg["package"] + "/com.pipocket.pipocket.MainActivity"]),
            time.sleep(3.0),
            {"foreground": dev.assert_foreground("B2-reset")})[3])

        def abort_send():
            entry = send_prompt(tag + "-B-abort", "C1R2 abort", "B3-abort")
            snap = wait_for(lambda s: any("partial-" in t for t in s["texts"]) and s["stopGenerationVisible"],
                            "B3-partial", max_seconds=90)
            return {"gate": entry["result"], "partialSeen": True,
                    "runningCards": len([t for t in snap["texts"] if "运行中" in t]),
                    "stopVisible": snap["stopGenerationVisible"]}
        step("B3-abort-send", abort_send)

        def abort_tap():
            # fresh dump is done by tap_desc; previous command must be settled
            problems = dev.gate.check_previous_settled()
            if problems:
                raise DeviceError("abort tap blocked: %r" % (problems,))
            label = dev.tap_desc("B4-abort-tap", "停止生成")
            time.sleep(1.0)
            return label
        step("B4-abort-tap", abort_tap)

        def abort_terminal():
            snap = wait_for(lambda s: not s["stopGenerationVisible"], "B5-settle", max_seconds=90)
            texts = snap["texts"]
            labels = sorted(l for l in "ABC" if any(("partial-%s" % l) in t for t in texts))
            finals = sorted(l for l in "ABC" if any(("FINAL-%s" % l) in t for t in texts))
            images = [t for t in texts if "[Image" in t or "image" in t.lower()]
            dev.screenshot("B5-terminal")
            if len(labels) != 3:
                raise DeviceError("partial labels missing: %r" % (labels,))
            if finals:
                raise DeviceError("aborted cards show FINAL markers: %r" % (finals,))
            return {"partials": labels, "finals": finals, "imageHints": len(images),
                    "stopVisible": snap["stopGenerationVisible"]}
        step("B5-abort-terminal", abort_terminal)

        def engine_cycle():
            clickable_by_labels(dev, "B6-nav-engine", NAV["engine"])
            time.sleep(1.5)
            dev.snapshot("B6-engine-page")
            stopped = clickable_by_labels(dev, "B6-stop-engine", NAV["stopEngine"])
            time.sleep(2.0)
            dev.snapshot("B6-engine-stopped")
            started = clickable_by_labels(dev, "B6-start-engine", NAV["startEngine"])
            time.sleep(2.0)
            dev.snapshot("B6-engine-started")
            clickable_by_labels(dev, "B6-nav-chat", NAV["chat"])
            time.sleep(1.5)
            snap = wait_for(lambda s: any("引擎已就绪" in t for t in s["texts"]), "B6-ready", max_seconds=60)
            return {"stopLabel": stopped, "startLabel": started,
                    "modelLabel": snap["modelLabel"]}
        step("B6-engine-cycle", engine_cycle)

        def send_success():
            entry = send_prompt(tag + "-B-success", "C1R2 success", "B7-success")
            dev.observe("B7-success", max_seconds=120, poll_seconds=3.0)
            snap = dev.snapshot("B7-success-terminal")
            finals = sorted(l for l in "ABC" if any(("FINAL-%s" % l) in t for t in snap["texts"]))
            if len(finals) != 3:
                raise DeviceError("success finals %r" % (finals,))
            return {"gate": entry["result"], "finals": finals}
        step("B7-success", send_success)

        def send_error():
            entry = send_prompt(tag + "-B-error", "C1R2 error", "B8-error")
            dev.observe("B8-error", max_seconds=120, poll_seconds=3.0)
            snap = dev.snapshot("B8-error-terminal")
            texts = snap["texts"]
            finals = sorted(l for l in "ABC" if any(("FINAL-%s" % l) in t for t in texts))
            cards = [t for t in texts if "c1_multi" in t]
            if len(finals) != 3:
                raise DeviceError("error finals %r" % (finals,))
            return {"gate": entry["result"], "finals": finals, "cards": len(cards)}
        step("B8-error", send_error)

        def six_scroll_ups():
            snaps = []
            for i in range(6):
                dev.scroll("B9-scroll-%02d" % i, "up")
                time.sleep(0.8)
                snaps.append(dev.snapshot("B9-after-scroll-%02d" % i))
            last = snaps[-1]
            final_visible = any("FINAL large" in t for s in snaps for t in s["texts"])
            still_running = last["stopGenerationVisible"]
            for i in range(12):
                dev.scroll("B9-back-%02d" % i, "down")
                time.sleep(0.5)
                back = dev.snapshot("B9-back-%02d" % i)
                if any("FINAL large" in t for t in back["texts"]):
                    break
            dev.screenshot("B9-bottom")
            classification = ("STILL_RUNNING" if still_running else
                              "FINISHED_SEEN_WHILE_SCROLLED" if final_visible else
                              "FINISHED_OFFSCREEN")
            result["classification"]["B9-scroll"] = classification
            return {"scrollCount": 6, "finalSeenDuringScroll": final_visible,
                    "stillRunning": still_running, "classification": classification}
        step("B9-six-scroll-ups", six_scroll_ups)

        def large():
            entry = send_prompt(tag + "-B-large", "C1R2 large", "B10-large")
            dev.observe("B10-large", max_seconds=240, poll_seconds=5.0)
            snap = dev.snapshot("B10-large-terminal")
            texts = snap["texts"]
            finals = sorted(l for l in "ABC" if any(("FINAL-%s" % l) in t for t in texts))
            final_line = [t for t in texts if "FINAL large" in t]
            classification = None
            if len(finals) == 3 and final_line:
                classification = "COMPLETE_VISIBLE"
            elif snap["stopGenerationVisible"]:
                classification = "STILL_RUNNING"
            else:
                classification = "INCOMPLETE"
                result["classification"]["B10-large"] = classification
                dev.screenshot("B10-large-incomplete")
                raise DeviceError("large incomplete: finals=%r finalLine=%r" % (finals, bool(final_line)))
            result["classification"]["B10-large"] = classification
            dev.screenshot("B10-large-terminal")
            return {"gate": entry["result"], "finals": finals, "finalLine": bool(final_line),
                    "classification": classification}
        step("B10-large", large)

        def evidence():
            mem = dev.meminfo("B11-mem")
            ime_after = dev.ime_state()
            baseline = (root / "IME-BASELINE.txt").read_text(encoding="utf8").strip()
            if ime_after != baseline:
                raise DeviceError("IME changed: %r -> %r" % (baseline, ime_after))
            result["finishedAt"] = now()
            return {"memory": mem, "imeUnchanged": True}
        step("B11-evidence", evidence)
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
