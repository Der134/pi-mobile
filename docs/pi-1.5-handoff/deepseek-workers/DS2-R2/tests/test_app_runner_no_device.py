#!/usr/bin/env python3
"""DS6-R2 no-device App runner tests.

Covers:
* the real ds6_app_runner.py main() lifecycle prepare -> capture(AWAITING confirm) ->
  confirm-visual -> capture -> verify -> cleanup against the fake device transport;
* the leader's five R1 rejection witnesses turned into green assertions (no stage identity
  mismatch, wrong parent/plain text/missing PNG cannot PASS, cleanup without ownership is
  blocked with zero destructive commands, real fixture events pass while injected test-only
  fields cannot, fresh fixture stage is defined and A/B/C have independent run identities);
* safety negatives (wrong APK/foreground/size, pre-existing extension, symlink escape,
  prefix sibling, fake extension path, wrong owner/nonce/serial, stale events);
* offline verify negatives (missing/old/wrong-size PNG, plain-text dump, stale bundle);
* controlled-canary byte digests and metadata-only user snapshot.

Everything runs against a virtual device filesystem; no real adb/phone action happens.
"""
import json
import os
import shutil
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "support"))
sys.dont_write_bytecode = True

import app_e2e as E  # noqa: E402
import ds6_canary as canary_mod  # noqa: E402
import ds6_common as common  # noqa: E402
import ds6_events as events_mod  # noqa: E402

RESULTS = []


def case(name):
    def wrap(fn):
        try:
            detail = fn()
            RESULTS.append({"case": name, "ok": True, "detail": detail})
            print("PASS", name)
        except Exception as exc:  # noqa: BLE001
            RESULTS.append({"case": name, "ok": False, "error": repr(exc),
                            "tb": traceback.format_exc()[-1600:]})
            print("FAIL", name, "->", repr(exc))
            print(traceback.format_exc()[-1800:])
        return fn

    return wrap


def not_pass(report):
    return report.get("verdict") != "PASS"


def prepare_matrix(sim):
    prep = sim.run_stage("prepare")
    assert prep["verdict"] == "PASS", prep
    bundle = sim.bundle()
    summary = sim.run_harness("matrix-faux.ts", bundle["workspace"])
    return prep, bundle, summary


def capture_with_visual_confirm(sim, extra=None, stage_dir=None):
    stage_dir = stage_dir or sim.out
    cap = sim.run_stage("capture", extra=extra)
    assert cap["verdict"] == "AWAITING_VISUAL_CONFIRM", cap
    assert cap["_exit"] == 4, cap
    req_path = os.path.join(stage_dir, "visual-confirm-request.json")
    request = sim.read_json(req_path)
    seens = []
    for shot in request["screenshots"]:
        seens += ["--seen-sha", shot["sha256"]]
    conf = sim.run_stage("confirm-visual", extra=(extra or []) + seens + [
        "--visual-note",
        "viewed all saved screenshots: 13 distinct tool cards, no failure badge, portrait 1080x2400",
    ])
    assert conf["verdict"] == "PASS", conf
    cap2 = sim.run_stage("capture", extra=extra)
    assert cap2["verdict"] == "PASS", cap2
    return cap, request, conf, cap2


def full_matrix(sim):
    prep, bundle, summary = prepare_matrix(sim)
    cap, request, conf, cap2 = capture_with_visual_confirm(sim)
    verify = sim.run_stage("verify")
    assert verify["verdict"] == "PASS", verify
    return prep, bundle, summary, cap, request, conf, cap2, verify


def copy_out(sim, name):
    target = os.path.join(sim.root, name)
    shutil.copytree(sim.out, target)
    return target


@case("witness1: one series identity carries prepare->capture; full App main lifecycle PASS")
def _():
    sim = E.Sim("witness1")
    try:
        prep, bundle, summary, cap, request, conf, cap2, verify = full_matrix(sim)
        series = sim.series()
        # prepare/capture/verify all belong to the same prepared series+run identity
        assert prep["runId"] == series["run_id"] == bundle["runId"], (
            prep["runId"], series["run_id"], bundle["runId"])
        assert bundle["seriesId"] == series["seriesId"]
        capture_json = sim.read_json(os.path.join(sim.out, "app-capture.json"))
        assert capture_json["runId"] == series["run_id"]
        assert capture_json["seriesId"] == series["seriesId"]
        assert capture_json["captureId"] and capture_json["captureId"] != capture_json["runId"]
        assert capture_json["engineProcess"]["pid"] == summary["pid"]
        assert verify["runId"] == series["run_id"]
        cleanup = sim.run_stage("cleanup")
        assert cleanup["verdict"] == "PASS", cleanup
        assert cleanup["checks"]["workspaceGone"] is True
        assert cleanup["checks"]["fixtureExtensionGone"] is True
        assert not sim.vm_exists(bundle["workspace"])
        # lead witness "normal prepare->capture must not reject the run id mismatch"
        assert cap2["verdict"] == "PASS"
        return {"prepareRunId": prep["runId"], "seriesId": series["seriesId"],
                "captureId": capture_json["captureId"], "enginePid": summary["pid"],
                "adbCalls": len(sim.calls())}
    finally:
        sim.close()


@case("witness2: wrong parent + plain text blob + missing screenshot cannot PASS")
def _():
    sim = E.Sim("witness2")
    try:
        full_matrix(sim)
        bad = copy_out(sim, "out-wrong-parent")
        capture_path = os.path.join(bad, "app-capture.json")
        capture = sim.read_json(capture_path)
        capture["engineProcess"]["parentCmdline"] = "/system/bin/sh NOT_THE_APP"
        capture["engineProcess"]["cmdline"] = "not-the-engine --mode rpc"
        sim.write_json(capture_path, capture)
        report = sim.run_stage("verify", out=bad)
        assert not_pass(report), report
        checks = report.get("checks") or {}
        assert checks.get("engineIsChildOfAppProcess") is False or checks.get("engine:eventCmdlineMatchesProc") is False
        # plain-text blob posing as cards
        bad2 = copy_out(sim, "out-blob")
        blob = E.dump_xml("blob")
        with open(os.path.join(bad2, "dump-01.xml"), "wb") as f:
            f.write(blob)
        capture2 = sim.read_json(os.path.join(bad2, "app-capture.json"))
        for dump in capture2["dumps"]:
            if dump["file"] == "dump-01.xml":
                dump["sha256"] = E.sha_bytes(blob)
                dump["bytes"] = len(blob)
        capture2["visualConfirmation"]["screenshotShas"] = [s["sha256"] for s in capture2["screenshots"]]
        sim.write_json(os.path.join(bad2, "app-capture.json"), capture2)
        report2 = sim.run_stage("verify", out=bad2)
        assert not_pass(report2), report2
        assert report2.get("ui", {}).get("allToolCardsInUi") is False
        # missing screenshot file, but the capture record still claims it
        bad3 = copy_out(sim, "out-missing-png")
        os.remove(os.path.join(bad3, "shot-01.png"))
        report3 = sim.run_stage("verify", out=bad3)
        assert not_pass(report3), report3
        return {"wrongParent": report["verdict"], "blob": report2["verdict"],
                "missingPng": report3["verdict"], "screenshotRecords": len(capture["screenshots"])}
    finally:
        sim.close()


@case("witness3: cleanup without ownership issues zero destructive commands")
def _():
    sim = E.Sim("witness3")
    try:
        prep = sim.run_stage("prepare")
        assert prep["verdict"] == "PASS", prep
        bundle = sim.bundle()
        ws = bundle["workspace"]
        os.remove(sim.host(ws + "/.ds6-owner.json"))
        before = len(sim.destructive_calls())
        cleanup = sim.run_stage("cleanup")
        after = sim.destructive_calls()
        assert not_pass(cleanup), cleanup
        assert len(after) == before, (before, after)
        assert sim.vm_exists(ws), "workspace must survive a failed ownership check"
        assert cleanup["verdict"] in ("REJECTED_INPUT", "BLOCKED")
        return {"verdict": cleanup["verdict"], "destructiveCommands": after}
    finally:
        sim.close()


@case("witness4: real fixture events PASS; injected test-only mark fields cannot")
def _():
    sim = E.Sim("witness4")
    try:
        scratch = os.path.join(sim.root, "fixture-ws")
        for name in ("sample.ts", "sample.initial.ts", "package.json", "tsconfig.json"):
            shutil.copyfile(os.path.join(E.DS6, "fixture", name), os.path.join(os.makedirs(scratch, exist_ok=True) or scratch, name))
        with open(os.path.join(scratch, "run-id.txt"), "w") as f:
            f.write("real-shape-run\n")
        with open(os.path.join(scratch, "run-nonce.txt"), "w") as f:
            f.write("real-shape-nonce\n")
        with open(os.path.join(scratch, "series-id.txt"), "w") as f:
            f.write("real-shape-series\n")
        # run harness directly on the host scratch dir (not a device path)
        work = os.path.join(sim.root, "harness-real")
        out_json = os.path.join(sim.root, "harness-real.json")
        import subprocess
        env = dict(sim.env)
        env["DS6_PROC_IDENTITY"] = json.dumps({"ppid": 700, "starttime": E.STARTTIME,
                                               "cmdline": E.ENGINE_CMDLINE, "uid": "10123"})
        proc = subprocess.run([E.NODE, os.path.join(HERE, "support", "fixture_harness.mjs"),
                               "--fixture", os.path.join(E.DS6, "fixture", "matrix-faux.ts"),
                               "--root", scratch, "--work", work, "--out", out_json],
                              env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        assert proc.returncode == 0, proc.stderr[-1200:]
        with open(os.path.join(scratch, "device-events.jsonl"), "rb") as f:
            raw = f.read()
        events = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
        initial = E.sha_file(os.path.join(E.DS6, "fixture", "sample.initial.ts"))
        real = events_mod.verify_matrix(events, initial)
        assert real["verdict"] == "PASS", real
        # Leader's R1 "positive control" shape: kind/commentInserted copied onto tool_result
        injected = [dict(e) for e in events]
        injected = [e for e in injected if e.get("type") != "disposition"]
        for event in injected:
            if event.get("type") == "tool_result" and (event.get("data") or {}).get("toolName") == "lens_diagnostic_mark":
                event["data"]["kind"] = "defer" if event["data"].get("input", {}).get("disposition") == "defer" else "suppress"
                event["data"]["commentInserted"] = True
        injected_result = events_mod.verify_matrix(injected, initial)
        assert injected_result["verdict"] == "FAILED", injected_result
        assert injected_result["checks"]["mark:joinedByCallId"] is False
        return {"realFixtureEvents": len(events), "realVerdict": real["verdict"],
                "injectedOnlyVerdict": injected_result["verdict"]}
    finally:
        sim.close()


def load_fresh_runs(sim, series):
    runs = []
    initial = None
    for label in "ABC":
        identity = series["labels"][label]
        stage_dir = os.path.join(sim.out, label)
        capture = sim.read_json(os.path.join(stage_dir, "app-capture.json"))
        raw = sim.read_json(os.path.join(stage_dir, "app-capture.json"))
        events_path = os.path.join(stage_dir, capture["eventsFile"]["path"])
        with open(events_path, "rb") as f:
            data = f.read()
        boundary = int(identity.get("boundary") or 0)
        sliced = data[boundary:].decode("utf-8", "replace")
        events = [json.loads(line) for line in sliced.splitlines() if line.strip()]
        session = next(e for e in events if e.get("type") == "session_start")
        first = events[0]
        runs.append({"label": label, "pid": first["data"]["pid"], "events": events,
                     "workspace": session["data"].get("cwd"),
                     "piLensHome": session["data"].get("piLensHome")})
    return runs


@case("witness5: fresh fixture stage defined; A/B/C independent runs in one series; verify-fresh PASS")
def _():
    sim = E.Sim("witness5")
    try:
        prep = sim.run_stage("prepare", extra=["--series-fresh", "--fresh-label", "A", "--fresh-stage", "defer"])
        assert prep["verdict"] == "PASS", prep
        bundle = sim.bundle()
        series = sim.series()
        assert series["fresh"] is True
        labels = [prep["runId"]]
        for label, stage in (("A", "defer"), ("B", "observe"), ("C", "verify")):
            if label != "A":
                nxt = sim.run_stage("prepare", extra=["--series-fresh", "--fresh-label", label, "--fresh-stage", stage])
                assert nxt["verdict"] == "PASS", nxt
                labels.append(nxt["runId"])
            sim.run_harness("fresh-faux.ts", bundle["workspace"], stage=stage)
            capture_with_visual_confirm(sim, extra=["--fresh-label", label],
                                        stage_dir=os.path.join(sim.out, label))
            series = sim.series()
        assert len(set(labels)) == 3, labels
        assert len({series["labels"][label]["run_id"] for label in "ABC"}) == 3
        assert {series["labels"][label]["seriesId"] for label in "ABC"} == {series["seriesId"]}
        verified = sim.run_stage("verify-fresh")
        assert verified["verdict"] == "PASS", verified
        # fresh negative: same pid as A must fail
        runs = load_fresh_runs(sim, series)
        bad = [dict(r) for r in runs]
        bad[2] = dict(bad[2], pid=bad[0]["pid"])
        assert events_mod.verify_fresh(bad, E.sha_file(os.path.join(E.DS6, "fixture", "sample.initial.ts")))["verdict"] == "FAILED"
        # fresh negative: state deleted between B and C
        bad2 = load_fresh_runs(sim, series)
        for event in bad2[2]["events"]:
            if event.get("type") == "file_state":
                event["data"]["sampleSha256"] = "0" * 64
                break
        assert events_mod.verify_fresh(bad2, E.sha_file(os.path.join(E.DS6, "fixture", "sample.initial.ts")))["verdict"] == "FAILED"
        cleanup = sim.run_stage("cleanup")
        assert cleanup["verdict"] == "PASS", cleanup
        return {"seriesId": series["seriesId"], "runIds": labels,
                "verifyFresh": verified["verdict"], "cleanup": cleanup["verdict"]}
    finally:
        sim.close()


@case("safety gates: wrong APK/foreground/size, pre-existing extension, symlink escape, siblings")
def _():
    results = {}
    sim = E.Sim("gate-apk", installed_bytes=b"a-different-installed-apk")
    try:
        results["wrongApk"] = sim.run_stage("prepare")["verdict"]
        assert results["wrongApk"] == "BLOCKED"
    finally:
        sim.close()
    sim = E.Sim("gate-foreground", foreground="mCurrentFocus=Window{1 u0 com.other.app/.Main}")
    try:
        results["wrongForeground"] = sim.run_stage("prepare")["verdict"]
        assert results["wrongForeground"] == "BLOCKED"
    finally:
        sim.close()
    sim = E.Sim("gate-size", screenshot_size=(1000, 2000))
    try:
        results["wrongScreenshot"] = sim.run_stage("prepare")["verdict"]
        assert results["wrongScreenshot"] == "BLOCKED"
    finally:
        sim.close()
    sim = E.Sim("gate-extension")
    try:
        ext = "/data/user/0/%s/files/pihome/extensions/ds6-r1-faux.ts" % E.PACKAGE
        sim.vm_write(ext, b"user-owned fixed-name extension")
        report = sim.run_stage("prepare")
        assert report["verdict"] == "BLOCKED", report
        assert sim.vm_read(ext) == b"user-owned fixed-name extension"
        for call in sim.destructive_calls():
            text = json.dumps(call)
            assert "/sdcard/Download/ds6-app-r1/" in text, text
        results["preExistingExtension"] = report["verdict"]
    finally:
        sim.close()
    sim = E.Sim("gate-symlink")
    try:
        sim.state["links"]["/sdcard/Download/ds6-app-r1"] = "/data/local/evil"
        sim.save_state()
        report = sim.run_stage("prepare")
        assert report["verdict"] == "BLOCKED", report
        results["symlinkEscape"] = report["verdict"]
    finally:
        sim.close()
    sim = E.Sim("gate-sibling")
    try:
        prep = sim.run_stage("prepare")
        assert prep["verdict"] == "PASS"
        bundle = sim.bundle()
        bundle["workspace"] = "/sdcard/Download/ds6-app-r1-other/run/workspace"
        sim.write_json(os.path.join(sim.out, "app-bundle.json"), bundle)
        report = sim.run_stage("capture")
        assert report["verdict"] == "REJECTED_INPUT", report
        results["prefixSibling"] = report["verdict"]
        # fake extension path must not be deleted by cleanup
        bundle = sim.bundle()
        real_ext = bundle["extensionPath"]
        bundle["extensionPath"] = "/sdcard/evil.ts"
        sim.write_json(os.path.join(sim.out, "app-bundle.json"), bundle)
        before = len(sim.destructive_calls())
        cleanup = sim.run_stage("cleanup")
        assert cleanup["verdict"] in ("BLOCKED", "REJECTED_INPUT"), cleanup
        assert len(sim.destructive_calls()) == before
        assert sim.vm_exists(real_ext)
        results["fakeExtensionPath"] = cleanup["verdict"]
    finally:
        sim.close()
    return results


@case("ownership/nonce/serial negatives reject before any destructive action")
def _():
    results = {}
    sim = E.Sim("gate-owner")
    try:
        assert sim.run_stage("prepare")["verdict"] == "PASS"
        ws = sim.bundle()["workspace"]
        owner = json.loads(sim.vm_read(ws + "/.ds6-owner.json"))
        owner["nonce"] = "f" * 32
        sim.vm_write(ws + "/.ds6-owner.json", json.dumps(owner, sort_keys=True).encode())
        before = len(sim.destructive_calls())
        report = sim.run_stage("capture")
        assert report["verdict"] in ("REJECTED_INPUT", "BLOCKED"), report
        assert len(sim.destructive_calls()) == before
        results["wrongOwner"] = report["verdict"]
    finally:
        sim.close()
    sim = E.Sim("gate-nonce")
    try:
        assert sim.run_stage("prepare")["verdict"] == "PASS"
        bundle = sim.bundle()
        bundle["nonce"] = "a" * 32
        sim.write_json(os.path.join(sim.out, "app-bundle.json"), bundle)
        before = len(sim.destructive_calls())
        report = sim.run_stage("capture")
        assert report["verdict"] in ("REJECTED_INPUT", "BLOCKED"), report
        assert len(sim.destructive_calls()) == before
        results["wrongNonce"] = report["verdict"]
    finally:
        sim.close()
    sim = E.Sim("gate-serial")
    try:
        assert sim.run_stage("prepare")["verdict"] == "PASS"
        sim.write_expect(serial="OTHER-SERIAL")
        before = len(sim.destructive_calls())
        report = sim.run_stage("capture")
        assert report["verdict"] == "REJECTED_INPUT", report
        assert len(sim.destructive_calls()) == before
        results["wrongSerial"] = report["verdict"]
    finally:
        sim.close()
    return results


@case("offline verify negatives: old/wrong-size PNG, tampered dump, stale events, no visual confirm")
def _():
    sim = E.Sim("verify-neg")
    try:
        full_matrix(sim)
        results = {}

        def mutate(name, fn):
            target = copy_out(sim, name)
            fn(target)
            report = sim.run_stage("verify", out=target)
            assert not_pass(report), (name, report)
            results[name] = report["verdict"]
            return report

        def old_png(target):
            capture = sim.read_json(os.path.join(target, "app-capture.json"))
            with open(os.path.join(target, "shot-old.png"), "wb") as f:
                f.write(E.png(1080, 2400, color=7))
            os.replace(os.path.join(target, "shot-old.png"), os.path.join(target, "shot-01.png"))

        mutate("oldPng", old_png)

        def wrong_size_png(target):
            capture = sim.read_json(os.path.join(target, "app-capture.json"))
            data = E.png(500, 800)
            with open(os.path.join(target, "shot-01.png"), "wb") as f:
                f.write(data)
            capture["screenshots"][0].update({"sha256": E.sha_bytes(data), "bytes": len(data),
                                              "width": 500, "height": 800})
            sim.write_json(os.path.join(target, "app-capture.json"), capture)

        mutate("wrongSizePng", wrong_size_png)

        def tampered_dump(target):
            with open(os.path.join(target, "dump-01.xml"), "ab") as f:
                f.write(b"<tampered/>")

        mutate("tamperedDump", tampered_dump)

        def stale_events(target):
            capture = sim.read_json(os.path.join(target, "app-capture.json"))
            path = os.path.join(target, capture["eventsFile"]["path"])
            with open(path, encoding="utf-8") as f:
                lines = [json.loads(line) for line in f if line.strip()]
            for event in lines:
                event["run_id"] = "old-run-id"
            with open(path, "w", encoding="utf-8") as f:
                for event in lines:
                    f.write(json.dumps(event) + "\n")

        mutate("staleEvents", stale_events)

        def no_visual(target):
            capture = sim.read_json(os.path.join(target, "app-capture.json"))
            capture["visualConfirmed"] = False
            capture.pop("visualConfirmation", None)
            sim.write_json(os.path.join(target, "app-capture.json"), capture)

        report = mutate("noVisualConfirm", no_visual)
        assert report.get("checks", {}).get("visualConfirmed") is False
        return results
    finally:
        sim.close()


@case("controlled canary byte digests detect content change; user areas metadata-only")
def _():
    sim = E.Sim("canary")
    try:
        old_state_env = os.environ.get("FAKE_ADB_STATE")
        os.environ["FAKE_ADB_STATE"] = sim.state_path
        dev = common.Device(sim.wrapper, E.SERIAL, E.PACKAGE, os.path.join(sim.root, "devlog"))
        files_root = "/data/user/0/%s/files" % E.PACKAGE
        record = canary_mod.create(dev, files_root, "canary-run-1")
        healthy = canary_mod.verify(dev, record, "canary-run-1")
        assert healthy["verdict"] == "PASS", healthy
        # same path, changed content -> must be detected
        sim.vm_write(record["dir"] + "/canary-a.bin", b"changed bytes at the same path\n")
        broken = canary_mod.verify(dev, record, "canary-run-1")
        assert broken["verdict"] == "FAILED" and broken["diffs"], broken
        # wrong run binding rejected
        try:
            canary_mod.verify(dev, record, "other-run")
            raise AssertionError("cross-run canary record accepted")
        except common.InputRejected:
            pass
        # user-visible areas: metadata only, no content read
        pihome = files_root + "/pihome"
        sim.vm_write(pihome + "/settings.json", b'{"probe":"metadata-only"}')
        sim.vm_write(pihome + "/sessions/s1.jsonl", b"session line\n")
        paths = {"piHome": pihome}
        meta_before = canary_mod.user_metadata(dev, paths)
        assert meta_before["contentRead"] is False
        sim.vm_write(pihome + "/sessions/s1.jsonl", b"session line changed\n")
        meta_after = canary_mod.user_metadata(dev, paths)
        diffs = canary_mod.diff_user_metadata(meta_before, meta_after)
        assert diffs, "metadata change not detected"
        return {"healthy": healthy["verdict"], "changedContent": broken["verdict"],
                "userContentRead": meta_before["contentRead"], "metadataDiffs": len(diffs)}
    finally:
        if old_state_env is None:
            os.environ.pop("FAKE_ADB_STATE", None)
        else:
            os.environ["FAKE_ADB_STATE"] = old_state_env
        sim.close()


def main():
    print(json.dumps({"cases": len(RESULTS),
                      "failed": [r["case"] for r in RESULTS if not r["ok"]]}, ensure_ascii=False))
    out = os.path.join(HERE, "app-runner-results.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"classification": "FACT",
                   "scope": "no-device App runner lifecycle + safety + real fixture shape; fake transport only",
                   "results": RESULTS}, f, ensure_ascii=False, indent=1)
    failed = [r for r in RESULTS if not r["ok"]]
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
