"""Fail-closed device driver: preparation chain, latch, send gate, evidence.

Hard rules implemented (DS3-R1 rework steps 3/4/5/6):
  1. every layout runs into a fresh per-call path (nonce); success requires this
     call's exit 0, the file created in this call, valid envelope, app window and
     archived UI anchors; two failures latch the failure and raise;
  2. a later read-only success (focus/dumpsys) never clears the latch; only a new
     complete valid preparation chain clears it;
  3. one owned no-idle retry per preparation, never two dumps at once;
  4. the send gate binds the current preparation id, exact composer text, the
     App's own session model/provider, serial/package/APK, foreground, a unique
     case id, and an idle session; then it verifies that the send actually took
     effect; otherwise no send and the case cannot pass;
  5. screenshots are size-checked against the device config and pause the run so
     a human can look at the image before the case continues.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import struct
import time
import uuid

from . import layout as L
from .session_probe import SessionProbe
from .state import StateStore, sha256_bytes
from .transport import SubprocessTransport, now_iso

ADB = "D:/Android/sdk/platform-tools/adb.exe"
ANDROIDCLI = "C:/Users/12648/AppData/AndroidCLI/android.exe"
SDK = "D:/Android/sdk"
MAIN_ACTIVITY = "com.pipocket.pipocket.MainActivity"


class DeviceError(RuntimeError):
    pass


class GateBlocked(RuntimeError):
    def __init__(self, reasons):
        self.reasons = list(reasons)
        super().__init__("send blocked: " + "; ".join(self.reasons))


class LatchFailed(RuntimeError):
    def __init__(self, reasons):
        self.reasons = list(reasons)
        super().__init__("preparation latch failed: " + "; ".join(self.reasons))


class VisualReviewPaused(RuntimeError):
    def __init__(self, entry):
        self.entry = entry
        super().__init__("paused for visual review: %s" % entry.get("path"))


class SendNotObserved(RuntimeError):
    pass


class PrepareResult:
    __slots__ = ("prepare_id", "nonce", "nodes", "payload_sha", "raw_len", "layout_path",
                 "attempts", "foreground", "started_at", "finished_at")

    def __init__(self, prepare_id, nonce, nodes, payload_sha, raw_len, layout_path,
                 attempts, foreground, started_at, finished_at):
        self.prepare_id = prepare_id
        self.nonce = nonce
        self.nodes = nodes
        self.payload_sha = payload_sha
        self.raw_len = raw_len
        self.layout_path = layout_path
        self.attempts = attempts
        self.foreground = foreground
        self.started_at = started_at
        self.finished_at = finished_at


class Device:
    def __init__(self, config, transport=None, session_probe=None):
        for key in ("deviceSerial", "package", "apkSha256", "fakeProvider", "fakeModel",
                    "evidenceRoot", "gateStateRoot", "screenshotSizes"):
            if key not in config:
                raise DeviceError("config missing %s" % key)
        self.cfg = dict(config)
        self.serial = config["deviceSerial"]
        self.package = config["package"]
        self.evidence = config["evidenceRoot"]
        os.makedirs(self.evidence, exist_ok=True)
        self.state = StateStore(config["gateStateRoot"])
        self.transport = transport or SubprocessTransport()
        self.sleep = config.get("sleep", time.sleep)
        self.focus_skew_s = float(config.get("focusSkewSeconds", 1.5))
        self.session = session_probe or SessionProbe(self._session_run, self.package)
        saved_apk = self.state.load_apk() or {}
        self.installed_apk_verified = saved_apk.get("sha256")
        self._last_prepare = None
        self._active_prepare = None

    # ------------------------------------------------------------------ plumbing
    def _record(self, name, argv, res, timeout):
        rec = self.state.append_command({
            "name": name, "argv": argv, "exit": res.exit, "runId": res.run_id,
            "startedAt": res.started_at, "finishedAt": res.finished_at,
            "timedOut": res.timed_out, "timeout": timeout,
            "stdoutSha256": sha256_bytes(res.stdout), "stderrSha256": sha256_bytes(res.stderr),
            "sessionId": self._extract_session_id(res),
            "sessionFinished": res.exit == 0,
        })
        return rec

    @staticmethod
    def _extract_session_id(res):
        blob = (res.stdout + res.stderr).decode("utf8", "replace")
        m = re.search(r"session[_-]?id[\"'\s:=]+([A-Za-z0-9._-]{4,})", blob, re.I)
        return m.group(1) if m else None

    def _adb(self, name, tail, timeout=60, allow_fail=False):
        argv = [self.cfg.get("adbPath", ADB), "-s", self.serial] + [str(x) for x in tail]
        res = self.transport.run(argv, timeout)
        self._record(name, argv, res, timeout)
        if res.exit != 0 and not allow_fail:
            raise DeviceError("%s failed exit=%s stderr=%s" % (name, res.exit, res.stderr[:200]))
        return res

    def _cli(self, name, target_path, extra, timeout=45, allow_fail=True):
        argv = [self.cfg.get("androidCliPath", ANDROIDCLI), "--sdk", self.cfg.get("sdk", SDK),
                "layout", "--device", self.serial, "--full", "--flat",
                "--output", str(target_path)] + [str(x) for x in extra]
        res = self.transport.run(argv, timeout)
        self._record(name, argv, res, timeout)
        if res.exit != 0 and not allow_fail:
            raise DeviceError("%s failed exit=%s" % (name, res.exit))
        return res

    # ------------------------------------------------------------------ preflight
    def preflight(self, tag="preflight", verify_apk=True):
        res = self._adb("preflight-devices", ["devices"])
        if self.serial not in res.text():
            raise DeviceError("device %s not in adb devices" % self.serial)
        self.assert_foreground(tag + "-foreground")
        if verify_apk:
            self.installed_apk_verified = self.verify_installed_apk(tag + "-apk")
        ime = self._adb("ime-get", ["shell", "settings", "get", "secure", "default_input_method"]).text().strip()
        rec = {"at": now_iso(), "serial": self.serial, "package": self.package,
               "apkSha256": self.installed_apk_verified, "expectedApkSha256": self.cfg["apkSha256"],
               "expectedModel": self.cfg["fakeModel"], "expectedProvider": self.cfg["fakeProvider"],
               "ime": ime}
        self._write(tag + "-preflight.json", rec)
        return rec

    def verify_installed_apk(self, tag):
        path = self._adb(tag + "-path", ["shell", "pm", "path", self.package]).text().strip()
        if not path.startswith("package:"):
            raise DeviceError("package %s is not installed" % self.package)
        device_path = path[len("package:"):].strip()
        local = os.path.join(self.evidence, tag + "-base.apk")
        self._adb(tag + "-pull", ["pull", device_path, local], timeout=300)
        if not os.path.isfile(local):
            raise DeviceError("APK pull produced no file")
        digest = hashlib.sha256(open(local, "rb").read()).hexdigest()
        os.remove(local)
        rec = {"devicePath": device_path, "sha256": digest, "expectedSha256": self.cfg["apkSha256"],
               "match": digest == self.cfg["apkSha256"], "pullCount": 1,
               "package": self.package, "serial": self.serial, "verifiedAt": now_iso()}
        self.state.save_apk(rec)
        self._write(tag + "-verify.json", rec)
        return digest

    # ------------------------------------------------------------------ focus
    def focus(self, tag="focus"):
        res = self._adb(tag, ["shell", "dumpsys", "window"])
        lines = [ln.strip() for ln in res.text().splitlines() if "mCurrentFocus=" in ln]
        if len(lines) != 1:
            raise DeviceError("ambiguous mCurrentFocus: %r" % lines)
        return lines[0]

    def assert_foreground(self, tag):
        current = self.focus(tag)
        if self.package not in current:
            raise DeviceError("%s: foreground is not %s: %s" % (tag, self.package, current))
        return current

    # ------------------------------------------------------------------ prepare chain
    def _latch_blockers(self):
        latch = self.state.load_latch()
        if latch.get("failed"):
            return ["preparation latch is failed: %s" % "; ".join(latch.get("reasons", [])[:3])]
        return []

    def _unfinished_session_blockers(self):
        last = self.state.last_command()
        if last and last.get("sessionId") and not last.get("sessionFinished"):
            return ["previous command %s still has unfinished session_id %s"
                    % (last.get("name"), last.get("sessionId"))]
        return []

    def prepare(self, tag, recovery=False):
        blockers = self._unfinished_session_blockers()
        if not recovery:
            blockers = self._latch_blockers() + blockers
        if blockers:
            raise GateBlocked(blockers)
        prepare_id = uuid.uuid4().hex[:10]
        nonce = "%s-%s" % (tag, prepare_id)
        target = os.path.join(self.evidence, "layout-%s.json" % nonce)
        started_epoch = time.time()
        started_at = now_iso()
        attempts = []
        res = None
        for attempt_name, extra in (("first", []), ("retry-no-idle", ["--no-idle"])):
            attempt = {"attempt": attempt_name, "prepareId": prepare_id, "ownedBy": "prepare:%s" % nonce,
                       "target": target, "at": now_iso()}
            try:
                res = self._cli("layout-%s" % attempt_name, target, extra, timeout=45, allow_fail=True)
                attempt["exit"] = res.exit
                attempt["timedOut"] = res.timed_out
            except Exception as exc:  # noqa: BLE001 - transport failure is a collection failure
                attempt["exit"] = None
                attempt["transportError"] = repr(exc)
            attempts.append(attempt)
            fresh = os.path.isfile(target) and os.path.getmtime(target) >= started_epoch - self.focus_skew_s
            attempt["freshFile"] = bool(fresh)
            if res is not None and res.exit == 0 and fresh:
                break
            if attempt_name == "retry-no-idle":
                break
        last_attempt = attempts[-1]
        failure_reasons = []
        if res is None or res.exit != 0:
            failure_reasons.append("layout exit=%r timedOut=%r after %d attempt(s)"
                                   % (None if res is None else res.exit,
                                      None if res is None else res.timed_out, len(attempts)))
        if not last_attempt.get("freshFile"):
            failure_reasons.append("layout target was not created in this call: %s" % target)
        nodes = None
        payload_sha = None
        raw_len = 0
        if not failure_reasons:
            raw = open(target, "rb").read()
            try:
                nodes, _payload = L.parse_layout_payload(raw)
                payload_sha = sha256_bytes(raw)
                raw_len = len(raw)
                if not L.anchor_ok(nodes):
                    failure_reasons.append("layout has no archived UI anchors: %r" % (L.ui_anchors(nodes),))
            except L.LayoutInvalid as exc:
                failure_reasons.append(str(exc))
        if not failure_reasons:
            try:
                foreground = self.assert_foreground(nonce + "-foreground")
            except DeviceError as exc:
                failure_reasons.append(str(exc))
                foreground = None
        if failure_reasons:
            self.state.latch_fail(failure_reasons)
            raise LatchFailed(failure_reasons)
        finished_at = now_iso()
        prep = PrepareResult(prepare_id, nonce, nodes, payload_sha, raw_len, target,
                             attempts, foreground, started_at, finished_at)
        self._last_prepare = prep
        self._active_prepare = prep
        self.state.latch_clear(prepare_id)
        self._write("prepare-%s.json" % nonce,
                    {"prepareId": prepare_id, "nonce": nonce, "target": target,
                     "payloadSha256": payload_sha, "rawBytes": raw_len, "attempts": attempts,
                     "foreground": foreground, "startedAt": started_at, "finishedAt": finished_at})
        return prep

    def snapshot(self, tag):
        prep = self.prepare(tag)
        return L.Snapshot(prep.prepare_id, prep.nonce, prep.nodes, prep.payload_sha, prep.raw_len)

    # ------------------------------------------------------------------ actions
    def _unique(self, candidates, what, tag):
        if len(candidates) != 1:
            raise DeviceError("%s: %s not unique (%d)" % (tag, what, len(candidates)))
        return candidates[0]

    def tap_node(self, tag, node, desc=""):
        bounds = L.parse_bounds(node.get("bounds"))
        if bounds is None:
            raise DeviceError("%s: cannot tap node without bounds (%s)" % (tag, desc))
        x1, y1, x2, y2 = bounds
        self._adb(tag, ["shell", "input", "tap", (x1 + x2) // 2, (y1 + y2) // 2])
        return {"desc": desc, "center": [(x1 + x2) // 2, (y1 + y2) // 2]}

    def tap_button(self, tag, desc):
        snap = self.snapshot(tag + "-pre")
        node = snap.buttons.get(desc)
        if node is None:
            raise DeviceError("%s: button %r not present" % (tag, desc))
        if not L.is_clickable(node):
            raise DeviceError("%s: button %r is not clickable" % (tag, desc))
        return self.tap_node(tag + "-tap", node, desc)

    def tap_nav(self, tag, label):
        if label not in L.NAV_LABELS:
            raise DeviceError("nav label not allowed: %r" % label)
        snap = self.snapshot(tag + "-pre")
        candidates = [n for n in snap.nodes
                      if L.node_class(n) == "android.view.View" and L.is_clickable(n) and L.node_desc(n) == label]
        node = self._unique(candidates, "nav %r" % label, tag)
        return self.tap_node(tag + "-tap", node, label)

    def tap_engine_action(self, tag, desc):
        snap = self.snapshot(tag + "-pre")
        candidates = [n for n in snap.nodes if L.is_clickable(n) and L.node_desc(n) == desc]
        node = self._unique(candidates, "engine action %r" % desc, tag)
        return self.tap_node(tag + "-tap", node, desc)

    def tap_composer(self, tag):
        snap = self.snapshot(tag + "-pre")
        if snap.composer is None:
            raise DeviceError("%s: composer EditText not present" % tag)
        return self.tap_node(tag + "-tap", snap.composer, "EditText")

    def clear_composer(self, tag):
        snap = self.snapshot(tag + "-check")
        if snap.composer is not None and snap.composer_text == "":
            return {"skipped": True, "composerText": ""}
        self.tap_composer(tag + "-focus")
        self._adb(tag + "-select-all", ["shell", "input", "keyevent", "KEYCODE_MOVE_END"])
        for _ in range(160):
            self._adb(tag + "-del", ["shell", "input", "keyevent", "KEYCODE_DEL"], allow_fail=True)

    def type_text(self, tag, text):
        if not text or "\n" in text:
            raise DeviceError("only single-line non-empty prompts are allowed")
        self._adb(tag, ["shell", "input", "text", text.replace(" ", "%s")])

    def scroll(self, tag, direction):
        snap = self.snapshot(tag + "-pre")
        candidates = [n for n in snap.nodes if "SCROLLABLE" in (n.get("interactions") or [])]
        node = self._unique(candidates, "scrollable list", tag)
        x1, y1, x2, y2 = L.parse_bounds(node.get("bounds"))
        x = (x1 + x2) // 2
        if direction == "up":
            start, end = y1 + 200, y2 - 200
        elif direction == "down":
            start, end = y2 - 200, y1 + 200
        else:
            raise DeviceError("direction must be up/down")
        before = {L.node_sha(n) for n in snap.nodes}
        self._adb(tag + "-swipe", ["shell", "input", "swipe", x, start, x, end, 500])
        self.sleep(float(self.cfg.get("scrollSettleSeconds", 0.8)))
        after_snap = self.snapshot(tag + "-post")
        after = {L.node_sha(n) for n in after_snap.nodes}
        return {"direction": direction, "beforeCount": len(before), "afterCount": len(after),
                "changed": before != after, "backToBottomVisible": after_snap.back_to_bottom_visible,
                "snapshot": after_snap}

    def screenshot(self, tag):
        self.assert_foreground(tag + "-foreground")
        res = self._adb(tag, ["exec-out", "screencap", "-p"], timeout=60)
        data = res.stdout
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise DeviceError("%s: screencap is not PNG" % tag)
        width, height = struct.unpack(">II", data[16:24])
        allowed = [tuple(x) for x in self.cfg["screenshotSizes"]]
        if (width, height) not in allowed:
            raise DeviceError("%s: screenshot %dx%d is not in configured sizes %r"
                              % (tag, width, height, allowed))
        path = os.path.join(self.evidence, "%s.png" % tag)
        with open(path, "wb") as f:
            f.write(data)
        digest = sha256_bytes(data)
        entry = {"tag": tag, "path": path, "sha256": digest, "width": width, "height": height,
                 "allowedSizes": allowed, "at": now_iso(),
                 "instruction": "A human must open this PNG and record approval before the run continues."}
        self.state.write_pending_visual(entry)
        raise VisualReviewPaused(entry)

    def approve_visual(self, digest):
        pending = self.state.load_pending_visual()
        if pending is None:
            raise DeviceError("no pending visual review")
        if pending.get("sha256") != digest:
            raise DeviceError("visual approval sha does not match pending screenshot")
        self.state.clear_pending_visual()
        self._write("visual-approval-%s.json" % digest[:12],
                    {"approvedSha256": digest, "path": pending.get("path"), "approvedAt": now_iso()})
        return pending

    def keyboard_state(self, tag="keyboard"):
        try:
            text = self._adb(tag, ["shell", "dumpsys", "input_method"], allow_fail=True).text()
        except Exception:  # noqa: BLE001
            return {"known": False, "reason": "dumpsys input_method unavailable"}
        m = re.search(r"mInputShown=(true|false)", text)
        return {"known": bool(m), "inputShown": (m.group(1) == "true") if m else None}

    def meminfo(self, tag):
        text = self._adb(tag, ["shell", "dumpsys", "meminfo", self.package], allow_fail=True).text()
        m = re.search(r"TOTAL PSS:\s*(\d+)", text) or re.search(r"TOTAL\s+(\d+)", text)
        rec = {"at": now_iso(), "totalPssKb": int(m.group(1)) if m else None}
        self._write(tag + "-meminfo.txt", text)
        return rec

    def reset_app(self, tag):
        self._adb(tag + "-force-stop", ["shell", "am", "force-stop", self.package], allow_fail=True)
        self._adb(tag + "-start", ["shell", "am", "start", "-n",
                                   self.package + "/" + MAIN_ACTIVITY])
        self.sleep(float(self.cfg.get("launchSettleSeconds", 3.0)))
        return self.assert_foreground(tag + "-foreground")

    # ------------------------------------------------------------------ send gate
    def _session_run(self, name, tail, timeout=60):
        return self._adb(name, tail, timeout=timeout, allow_fail=False)

    def send_blockers(self, snapshot, case_id, prompt):
        reasons = list(self._latch_blockers()) + list(self._unfinished_session_blockers())
        if self._last_prepare is None:
            reasons.append("no successful preparation chain")
        last = self.state.last_command()
        if last is not None and last.get("exit") != 0:
            reasons.append("last command %s exited %r; recovery needs a new complete preparation chain"
                           % (last.get("name"), last.get("exit")))
        if snapshot.page() != "chat":
            reasons.append("current page is %r, not chat" % snapshot.page())
        if snapshot.composer is None:
            reasons.append("composer is absent")
        if snapshot.composer_text != prompt:
            reasons.append("composer text %r != exact prompt %r" % (snapshot.composer_text, prompt))
        if snapshot.stop_visible:
            reasons.append("a run is still active (stop button visible)")
        if not snapshot.send_clickable:
            reasons.append("send button is not clickable")
        if case_id in self.state.load_sends():
            reasons.append("case-id %r already used" % case_id)
        if self.serial != self.cfg["deviceSerial"]:
            reasons.append("device serial mismatch")
        if self.installed_apk_verified is None:
            reasons.append("installed APK was not verified in preflight")
        elif self.installed_apk_verified != self.cfg["apkSha256"]:
            reasons.append("installed APK sha %r != expected %r"
                           % (self.installed_apk_verified, self.cfg["apkSha256"]))
        path = self._adb("sendcheck-pm-path", ["shell", "pm", "path", self.package], allow_fail=True).text().strip()
        if not path.startswith("package:"):
            reasons.append("package is not installed at send time")
        provider_buttons = snapshot.provider_buttons
        if len(provider_buttons) != 1 or not provider_buttons[0].startswith("probe-"):
            reasons.append("provider button is not the single expected probe provider: %r" % provider_buttons)
        try:
            sess = self.session.latest()
        except Exception as exc:  # noqa: BLE001
            reasons.append("cannot read App session state: %s" % exc)
            sess = None
        if sess is not None:
            if sess.get("provider") != self.cfg["fakeProvider"]:
                reasons.append("session provider %r != %r" % (sess.get("provider"), self.cfg["fakeProvider"]))
            if sess.get("modelId") != self.cfg["fakeModel"]:
                reasons.append("session model %r != %r" % (sess.get("modelId"), self.cfg["fakeModel"]))
        return reasons, sess

    def send(self, case_id, prompt, mode, tag):
        prep = self.prepare(tag + "-prepare")
        snap = L.Snapshot(prep.prepare_id, prep.nonce, prep.nodes, prep.payload_sha, prep.raw_len)
        reasons, sess = self.send_blockers(snap, case_id, prompt)
        self._write(tag + "-sendcheck.json",
                    {"caseId": case_id, "prompt": prompt, "mode": mode,
                     "prepareId": prep.prepare_id, "blocked": bool(reasons), "reasons": reasons,
                     "snapshot": snap.to_dict(),
                     "session": None if sess is None else {k: sess.get(k) for k in ("path", "sha256", "provider", "modelId")}})
        if reasons:
            raise GateBlocked(reasons)
        baseline_cards = sorted(snap.card_hashes())
        baseline_users = len(sess["users"])
        sent_ms = int(time.time() * 1000)
        send_node = snap.buttons[L.SEND_BUTTON]
        self.tap_node(tag + "-tap-send", send_node, L.SEND_BUTTON)
        entry = {"caseId": case_id, "prompt": prompt, "mode": mode, "sentAtMs": sent_ms,
                 "prepareId": prep.prepare_id, "prepareNonce": prep.nonce,
                 "preparePayloadSha256": prep.payload_sha,
                 "snapshotSha256": sha256_bytes(json.dumps(snap.to_dict(), ensure_ascii=False,
                                                           sort_keys=True).encode("utf8")),
                 "baselineCardHashes": baseline_cards, "baselineUserCount": baseline_users,
                 "modelId": sess.get("modelId"), "provider": sess.get("provider"),
                 "apkSha256": self.installed_apk_verified, "serial": self.serial,
                 "package": self.package, "foreground": prep.foreground,
                 "sessionBeforeSha256": sess.get("sha256")}
        self.state.record_send(case_id, entry)
        self._write(tag + "-send-record.json", entry)
        observed = self.wait_send_effect(tag, timeout=float(self.cfg.get("sendEffectSeconds", 20)))
        entry["sendEffect"] = observed
        entry["sendObserved"] = True
        self._write(tag + "-send-record.json", entry)
        return entry

    def wait_send_effect(self, tag, timeout=20, poll=None):
        poll = float(self.cfg.get("pollSeconds", 1.0)) if poll is None else poll
        deadline = time.time() + timeout
        last = None
        while time.time() <= deadline:
            try:
                snap = self.snapshot(tag + "-effect")
            except (GateBlocked, LatchFailed) as exc:
                raise SendNotObserved("cannot confirm send effect: %s" % exc)
            last = {"composerText": snap.composer_text, "stopVisible": snap.stop_visible,
                    "cards": len(snap.cards), "page": snap.page()}
            if snap.composer_text == "" and (snap.stop_visible or len(snap.cards) > 0):
                return {"confirmed": True, "observed": last, "composerCleared": True}
            self.sleep(poll)
        raise SendNotObserved("send effect not observed within %.1fs: %r" % (timeout, last))

    # ------------------------------------------------------------------ helpers
    def poll_until(self, tag, predicate, timeout, poll=None, require_stop_gone=False):
        poll = float(self.cfg.get("pollSeconds", 3.0)) if poll is None else poll
        deadline = time.time() + timeout
        history = []
        while time.time() <= deadline:
            snap = self.snapshot("%s-%03d" % (tag, len(history)))
            history.append({"at": now_iso(), "stopVisible": snap.stop_visible,
                            "cards": len(snap.cards), "assistantTexts": snap.assistant_texts,
                            "backToBottomVisible": snap.back_to_bottom_visible,
                            "composerText": snap.composer_text})
            if predicate(snap):
                return snap, history
            if require_stop_gone and not snap.stop_visible:
                return snap, history
            self.sleep(poll)
        return None, history

    def _write(self, name, obj):
        path = os.path.join(self.evidence, name)
        with open(path, "w", encoding="utf8", newline="\n") as f:
            json.dump(obj, f, indent=1, ensure_ascii=False)
        return path