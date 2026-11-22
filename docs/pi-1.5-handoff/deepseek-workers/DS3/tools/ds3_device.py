"""DS3 device driver for DS6 execution.  No product knowledge beyond the
already-verified UI labels; every action records raw evidence.

Rules implemented here (COMMON 11/12, DS3 step 2):
  - never Android BACK; reset via am force-stop
  - one layout read at a time; on timeout a single --no-idle retry, never two dumps
  - raw JSON kept verbatim; XML is a UTF-8 mapping of the same nodes
  - before send: fresh dump -> snapshot -> device_gate.gate_send -> only then tap
  - each phase asserts foreground package and screenshot size
"""
import datetime, hashlib, json, os, re, subprocess, sys, time
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import device_gate  # noqa: E402

ADB = "D:/Android/sdk/platform-tools/adb.exe"
ANDROIDCLI = "C:/Users/12648/AppData/AndroidCLI/android.exe"
SDK = "D:/Android/sdk"


def now():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec="milliseconds")


class DeviceError(RuntimeError):
    pass


class Device:
    def __init__(self, serial, package, evidence_dir, config, state_dir):
        self.serial = serial
        self.package = package
        self.evidence = Path(evidence_dir)
        self.evidence.mkdir(parents=True, exist_ok=True)
        self.config = config
        self.state = device_gate.State(str(state_dir))
        self.gate = device_gate.Gate(self.state, config)
        self.apk_sha_cache = None

    # ---------------- low-level command wrapper ----------------
    def run(self, name, args, timeout=60, allow_fail=False, record=True):
        argv = [ADB, "-s", self.serial, *map(str, args)]
        try:
            proc = subprocess.run(argv, capture_output=True, timeout=timeout)
            code, out, err = proc.returncode, proc.stdout, proc.stderr
        except subprocess.TimeoutExpired as exc:
            out = exc.stdout or b""
            err = (exc.stderr or b"") + b"\n[TIMEOUT after %ds]" % timeout
            code = 124
        (self.evidence / (name + ".stderr")).write_bytes(err or b"")
        if record:
            self.state.append_command({
                "name": name, "argv": argv, "exit": code,
                "sessionId": self._session_id(out, err),
                "sessionFinished": code == 0,
                "stdoutSha256": hashlib.sha256(out or b"").hexdigest()})
        if code != 0 and not allow_fail:
            raise DeviceError("%s exit=%s stderr=%s" % (name, code, (err or b"").decode("utf8", "replace")[:300]))
        (self.evidence / (name + ".stdout.bin")).write_bytes(out or b"")
        return out or b""

    @staticmethod
    def _session_id(out, err):
        blob = ((out or b"") + (err or b"")).decode("utf8", "replace")
        m = re.search(r"session[_-]?id[\"'\s:=]+([A-Za-z0-9._-]{4,})", blob, re.I)
        return m.group(1) if m else None

    # ---------------- reads ----------------
    def focus(self):
        text = self.run("focus", ["shell", "dumpsys", "window"]).decode("utf8", "replace")
        lines = [l.strip() for l in text.splitlines() if "mCurrentFocus=" in l]
        if len(lines) != 1:
            raise DeviceError("ambiguous mCurrentFocus: %r" % (lines,))
        return lines[0]

    def assert_foreground(self, tag):
        current = self.focus()
        if self.package not in current:
            raise DeviceError("%s: foreground is not %s: %s" % (tag, self.package, current))
        return current

    def screenshot(self, tag, expect_sizes=((1440, 3168), (3168, 1440))):
        self.assert_foreground(tag)
        image = self.run(tag, ["exec-out", "screencap", "-p"], timeout=60)
        if not image.startswith(b"\x89PNG\r\n\x1a\n"):
            raise DeviceError(tag + ": screencap is not PNG")
        import struct
        size = struct.unpack(">II", image[16:24])
        if expect_sizes and size not in expect_sizes:
            raise DeviceError("%s: screenshot size %r not in %r" % (tag, size, expect_sizes))
        (self.evidence / (tag + ".png")).write_bytes(image)
        return {"path": str(self.evidence / (tag + ".png")), "size": size}

    def layout(self, tag):
        """One read.  On timeout exactly one --no-idle retry."""
        self.assert_foreground(tag + "-foreground")
        target = self.evidence / (tag + ".json")
        base = [ANDROIDCLI, "--sdk", SDK, "layout", "--device", self.serial,
                "--full", "--flat", "--output", str(target)]
        tries = []
        for attempt, extra in (("first", []), ("no-idle", ["--no-idle"])):
            argv = base + extra
            try:
                proc = subprocess.run(argv, capture_output=True, timeout=45)
                code = proc.returncode
                err = proc.stderr
            except subprocess.TimeoutExpired as exc:
                code = 124
                err = b"[TIMEOUT] " + (exc.stderr or b"")
            tries.append({"attempt": attempt, "exit": code, "stderr": err.decode("utf8", "replace")[:500]})
            self.state.append_command({"name": tag + "-" + attempt, "argv": argv, "exit": code,
                                       "sessionId": None, "sessionFinished": code == 0})
            (self.evidence / (tag + "-" + attempt + ".stderr")).write_bytes(err or b"")
            if code == 0 and target.exists():
                break
            if attempt == "first":
                continue
        if not target.exists():
            raise DeviceError(tag + ": layout failed: " + json.dumps(tries))
        windows = json.loads(target.read_text(encoding="utf8"))
        nodes = []
        for window in windows:
            if window.get("type") != "APPLICATION":
                continue
            for n in window.get("content", []):
                nodes.append(n)
        xml = ET.Element("hierarchy", {"source": "AndroidCLI JSON mapped to UTF-8 XML; raw JSON retained"})
        for n in nodes:
            props = {}
            for key in ("text", "content-desc", "class", "bounds", "resource-id"):
                value = "".join(c if ord(c) >= 32 or c in "\n\r\t" else "\\u%04x" % ord(c)
                                for c in str(n.get(key, "")))
                props[key] = value
            interactions = n.get("interactions", [])
            state = n.get("state", [])
            props.update({
                "clickable": str("CLICKABLE" in interactions).lower(),
                "scrollable": str("SCROLLABLE" in interactions).lower(),
                "focused": str("FOCUSED" in state).lower(),
                "checked": str("CHECKED" in state).lower(),
                "enabled": str("DISABLED" not in state).lower()})
            ET.SubElement(xml, "node", props)
        ET.ElementTree(xml).write(self.evidence / (tag + ".xml"), encoding="utf-8")
        return {"nodes": nodes, "tree": xml, "tries": tries, "windows": len(windows)}

    # ---------------- derived snapshot ----------------
    def snapshot(self, tag):
        read = self.layout(tag)
        nodes = read["nodes"]
        focus = self.assert_foreground(tag)
        composer = None
        model = None
        provider = None
        stop = False
        send = False
        texts = []
        for n in nodes:
            cls = n.get("class") or ""
            text = n.get("text") or ""
            desc = n.get("content-desc") or ""
            if text:
                texts.append(text)
            if cls == "android.widget.EditText" and ("输入消息" in (n.get("hint") or "") or text):
                composer = n
            if "引擎已就绪" in desc:
                m = re.search(r"引擎已就绪：([^ ·\n]+)", desc)
                if m:
                    model = m.group(1)
            if cls == "android.widget.Button" and desc.startswith("probe-"):
                provider = desc
            if desc == "停止生成":
                stop = True
            if desc == "发送":
                send = True
        composer_text = (composer or {}).get("text") or ""
        snap = {"tag": tag, "foreground": focus, "serial": self.serial,
                "apkSha256": self.apk_sha_cache, "modelLabel": model,
                "providerButton": provider, "text": composer_text,
                "stopGenerationVisible": stop, "sendVisible": send,
                "texts": texts, "nodeCount": len(nodes)}
        (self.evidence / (tag + "-snapshot.json")).write_text(
            json.dumps(snap, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")
        return snap

    # ---------------- actions ----------------
    def tap_desc(self, tag, desc, require_clickable=True):
        read = self.layout(tag + "-before-tap")
        found = [n for n in read["nodes"] if (n.get("content-desc") or "") == desc]
        if require_clickable:
            found = [n for n in found if "CLICKABLE" in (n.get("interactions") or [])]
        if len(found) != 1:
            raise DeviceError("%s: target %r not unique: %d" % (tag, desc, len(found)))
        x1, y1, x2, y2 = map(int, re.findall(r"\d+", found[0].get("bounds", "")))
        self.run(tag, ["shell", "input", "tap", (x1 + x2) // 2, (y1 + y2) // 2])
        return {"desc": desc, "center": [(x1 + x2) // 2, (y1 + y2) // 2]}

    def tap_composer(self, tag):
        read = self.layout(tag + "-composer")
        found = [n for n in read["nodes"] if (n.get("class") or "") == "android.widget.EditText"]
        if len(found) != 1:
            raise DeviceError("%s: composer not unique: %d" % (tag, len(found)))
        x1, y1, x2, y2 = map(int, re.findall(r"\d+", found[0].get("bounds", "")))
        self.run(tag, ["shell", "input", "tap", (x1 + x2) // 2, (y1 + y2) // 2])

    def clear_composer(self, tag):
        read = self.layout(tag + "-clear")
        found = [n for n in read["nodes"] if (n.get("class") or "") == "android.widget.EditText"]
        if len(found) != 1:
            raise DeviceError("%s: composer not unique" % tag)
        x1, y1, x2, y2 = map(int, re.findall(r"\d+", found[0].get("bounds", "")))
        self.run(tag + "-tap", ["shell", "input", "tap", (x1 + x2) // 2, (y1 + y2) // 2])
        # local key handling: select-all + delete (no Android BACK)
        self.run(tag + "-select-all", ["shell", "input", "keyevent", "KEYCODE_MOVE_END"])
        for _ in range(160):
            self.run(tag + "-del", ["shell", "input", "keyevent", "KEYCODE_DEL"], record=False)

    def type_text(self, tag, text):
        if not text:
            raise DeviceError("empty text")
        if "\n" in text or "\n" in text:
            raise DeviceError("multi-line prompt not supported; keep a single line")
        self.run(tag, ["shell", "input", "text", text.replace(" ", "%s")])

    def scroll(self, tag, direction):
        read = self.layout(tag + "-scrollable")
        found = [n for n in read["nodes"] if "SCROLLABLE" in (n.get("interactions") or [])]
        if len(found) != 1:
            raise DeviceError(tag + ": scrollable not unique: %d" % len(found))
        x1, y1, x2, y2 = map(int, re.findall(r"\d+", found[0].get("bounds", "")))
        x = (x1 + x2) // 2
        if direction == "down":
            start, end = y2 - 200, y1 + 200
        elif direction == "up":
            start, end = y1 + 200, y2 - 200
        else:
            raise DeviceError("direction must be up/down")
        self.run(tag, ["shell", "input", "swipe", x, start, x, end, 500])

    def meminfo(self, tag):
        out = self.run(tag, ["shell", "dumpsys", "meminfo", self.package]).decode("utf8", "replace")
        total = re.search(r"TOTAL PSS:\s+(\d+)", out) or re.search(r"TOTAL\s+(\d+)", out)
        rec = {"tag": tag, "at": now(), "totalPssKb": int(total.group(1)) if total else None}
        (self.evidence / (tag + ".meminfo.txt")).write_text(out, encoding="utf8", newline="\n")
        with (self.evidence / "memory.jsonl").open("a", encoding="utf8", newline="\n") as f:
            f.write(json.dumps(rec) + "\n")
        return rec

    def installed_apk_sha(self, tag="installed-base"):
        path = self.run(tag + "-path", ["shell", "pm", "path", self.package]).decode("utf8").strip()
        if not path.startswith("package:"):
            raise DeviceError("package not installed: %r" % path)
        device_path = path[len("package:"):]
        local = self.evidence / (tag + ".apk")
        self.run(tag + "-pull", ["pull", device_path, str(local)], timeout=180)
        sha = hashlib.sha256(local.read_bytes()).hexdigest()
        local.unlink()  # 100+ MB copy kept out of evidence tree; sha retained
        return sha

    def send_gated(self, case_id, expected_text, tag):
        snap = self.snapshot(tag + "-sendcheck")
        entry = self.gate.gate_send(case_id, expected_text, snap)
        self.tap_desc(tag + "-tap-send", "发送")
        (self.evidence / (tag + "-send-entry.json")).write_text(
            json.dumps(entry, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")
        return entry

    def observe(self, tag, max_seconds, poll_seconds=5.0, expect_ready=False):
        """Poll one read at a time; no overlapping dumps.  Returns timeline."""
        timeline = []
        deadline = time.time() + max_seconds
        while time.time() <= deadline:
            snap = self.snapshot(tag + "-obs-%02d" % len(timeline))
            timeline.append({"at": now(), "stopGenerationVisible": snap["stopGenerationVisible"],
                             "sendVisible": snap["sendVisible"], "texts": snap["texts"][:40],
                             "nodeCount": snap["nodeCount"]})
            if expect_ready:
                if not snap["stopGenerationVisible"]:
                    break
            elif snap["stopGenerationVisible"]:
                time.sleep(poll_seconds)
                continue
            else:
                break
            time.sleep(poll_seconds)
        (self.evidence / (tag + "-timeline.json")).write_text(
            json.dumps(timeline, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")
        return timeline

    def ime_state(self):
        return self.run("ime-get", ["shell", "settings", "get", "secure", "default_input_method"]).decode("utf8").strip()
