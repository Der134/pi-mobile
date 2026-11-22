#!/usr/bin/env python3
"""DS6-R2 App EngineService channel runner (prepare / capture / verify / cleanup).

Channel separation (unchanged): only this runner may fill App/page rows. The standalone
CLI probe is a separate channel and can never pass this verifier.

DS6-R2 lifecycle contract:
* One persistent *series* binds prepare/capture/verify/cleanup to the same nonce, device,
  package, APK and fixture (common.make_series/load_series). Capture stages get their own
  captureId but must belong to the prepared series identity; prepare/capture never invent
  a new random run that capture could not match.
* The public workspace is created by this script under /sdcard/Download/ds6-app-r1/<series>/
  with a read-back ownership marker; every write/delete re-reads readlink -f, the real-path
  containment and the owner marker before acting. A pre-existing fixed-name extension is
  never overwritten; cleanup only removes content this runner created.
* capture pulls the *downloaded XML file* (adb pull) instead of treating pull stdout as XML,
  checks the dump/pull exit codes and re-reads the local file. Screenshots are saved and
  re-read as PNG; a human visual confirmation gate (confirm-visual stage) must succeed
  before capture can PASS.
* verify rejects a wrong parent process, stale/foreign events, a plain text blob posing as
  tool cards, a missing/old/wrong-size PNG and any unreadable dump; each check is explicit,
  there is no tautological "or True" branch.
* fresh A/B/C have real deployment/switch entries (fresh-stage.txt + per-label run ids in
  one series) and three independent process identities.
"""
import argparse
import json
import os
import posixpath
import re
import shlex
import sys
import time
import uuid
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ds6_common as common
import ds6_events as events_mod
import ds6_pid as pid_mod

FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixture")
USER_WS_PREFIX = "/sdcard/Download/ds6-app-r1"
EXTENSION_NAME = "ds6-r1-faux.ts"
FIXTURE_FILES = ("sample.ts", "sample.initial.ts", "package.json", "tsconfig.json")
FRESH_STAGE_FILE = "fresh-stage.txt"
SERIES_ID_FILE = "series-id.txt"
TOOL_NAMES = list(events_mod.EXPECTED_TOOLS)
FRESH_TOOLS = ("pi_lens_activate_tools", "lens_diagnostics", "lens_diagnostic_mark")
VISUAL_CONFIRM = "visual-confirm.json"
VISUAL_REQUEST = "visual-confirm-request.json"
EXIT_AWAITING_VISUAL_CONFIRM = 4
ALLOWED_FRESH_STAGES = ("defer", "observe", "verify")


# ------------------------------------------------------------------ public workspace


def public_run_root(series):
    return USER_WS_PREFIX + "/" + series["run_id"]


def public_workspace(series):
    return public_run_root(series) + "/workspace"


def _norm_public(path):
    return posixpath.normpath(path)


def readlink(dev, path):
    return dev.shell("readlink -f " + shlex.quote(path)).stdout.decode("utf-8", "replace").strip()


def shell_bytes(dev, command, stdin=None, timeout=120):
    return dev.shell(command, stdin=stdin, timeout=timeout).stdout


def shell_text(dev, command, stdin=None, timeout=120):
    return shell_bytes(dev, command, stdin=stdin, timeout=timeout).decode("utf-8", "replace")


def run_as_text(dev, command, stdin=None, timeout=120):
    return dev.run_as(command, stdin=stdin, timeout=timeout).stdout.decode("utf-8", "replace")


def sha_device_shell(dev, path):
    out = shell_text(dev, "sha256sum %s 2>/dev/null || true" % shlex.quote(path)).strip()
    return out.split()[0] if out else None


def sha_device_run_as(dev, path):
    out = run_as_text(dev, "sha256sum %s 2>/dev/null || true" % shlex.quote(path)).strip()
    return out.split()[0] if out else None


def require_readlink_equal(dev, path, label, expected=None):
    real = readlink(dev, path)
    if real != (path if expected is None else expected):
        raise common.Blocked(
            "%s resolves elsewhere (symlink/escape): %r -> %r" % (label, path, real)
        )
    return real


def owner_payload(series, ws):
    return {
        "classification": "FACT",
        "seriesId": series["seriesId"],
        "run_id": series["run_id"],
        "nonce": series["nonce"],
        "package": series["packageName"],
        "serial": series["serial"],
        "apkSha256": series["apkSha256"],
        "workspace": ws,
        "createdBy": "ds6_app_runner",
        "createdAt": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }


def write_owner(dev, path, owner):
    payload = (json.dumps(owner, sort_keys=True) + "\n").encode("utf-8")
    dev.shell("cat > " + shlex.quote(path), stdin=payload)
    raw = shell_bytes(dev, "cat " + shlex.quote(path))
    try:
        got = json.loads(raw or b"{}")
    except ValueError:
        raise common.Blocked("ownership marker unreadable after write: %r" % path)
    if got != owner:
        raise common.Blocked("ownership marker readback mismatch: %r" % path)
    return owner


def read_owner(dev, path):
    raw = shell_bytes(dev, "cat %s 2>/dev/null || true" % shlex.quote(path))
    try:
        return json.loads(raw or b"{}")
    except ValueError:
        return {}


def prepare_public_workspace(dev, series, bundle_dir):
    """Create this series' public run root/workspace and verify the real path."""
    prefix = USER_WS_PREFIX
    storage_real = readlink(dev, "/sdcard")
    if not storage_real.startswith("/") or posixpath.normpath(storage_real) != storage_real:
        raise common.Blocked("public storage has no normalized canonical path")
    prefix_real = require_readlink_equal(dev, prefix, "public probe prefix", storage_real + "/Download/ds6-app-r1")
    dev.shell("mkdir -p " + shlex.quote(prefix))
    require_readlink_equal(dev, prefix, "public probe prefix", prefix_real)
    run_root = public_run_root(series)
    ws = public_workspace(series)
    if _norm_public(run_root) != run_root or _norm_public(ws) != ws:
        raise common.InputRejected("computed public workspace is not normalized")
    existing = shell_text(dev, "test -e %s && echo yes || echo no" % shlex.quote(run_root)).strip()
    if existing == "yes":
        raise common.Blocked(
            "public run root already exists (%s); refusing to reuse/overwrite another series" % run_root
        )
    dev.shell("mkdir -p " + shlex.quote(ws))
    run_root_real = require_readlink_equal(dev, run_root, "public run root", prefix_real + "/" + series["run_id"])
    ws_real = require_readlink_equal(dev, ws, "public workspace", run_root_real + "/workspace")
    if run_root_real != prefix_real + "/" + series["run_id"]:
        raise common.Blocked(
            "public run root real path is not under the probe prefix: %r vs %r"
            % (run_root_real, prefix_real)
        )
    if ws_real != run_root_real + "/workspace":
        raise common.Blocked("public workspace real path is not the run root child")
    owner = owner_payload(series, ws)
    write_owner(dev, ws + "/.ds6-owner.json", dict(owner))
    write_owner(dev, run_root + "/.ds6-owner.json", dict(owner))
    return {
        "prefix": prefix,
        "prefixReal": prefix_real,
        "runRoot": run_root,
        "runRootReal": run_root_real,
        "workspace": ws,
        "workspaceReal": ws_real,
        "owner": owner,
    }


def verify_public_workspace(dev, series, bundle, mode):
    """Re-read realpath + ownership before any read/delete of the public workspace."""
    if not isinstance(bundle, dict):
        raise common.InputRejected("app bundle missing")
    if bundle.get("seriesId") != series["seriesId"] or bundle.get("runId") != series["run_id"]:
        raise common.InputRejected("app bundle belongs to another series/run")
    if bundle.get("nonce") != series["nonce"]:
        raise common.InputRejected("app bundle nonce does not match the prepared series")
    ws = bundle.get("workspace")
    run_root = bundle.get("runRoot")
    expected_ws = public_workspace(series)
    expected_root = public_run_root(series)
    if ws != expected_ws or run_root != expected_root:
        raise common.InputRejected("app bundle workspace/run root are not this series' probe paths")
    storage_real = readlink(dev, "/sdcard")
    if not storage_real.startswith("/") or posixpath.normpath(storage_real) != storage_real:
        raise common.Blocked("public storage has no normalized canonical path")
    prefix_real = require_readlink_equal(dev, USER_WS_PREFIX, "public probe prefix", storage_real + "/Download/ds6-app-r1")
    root_real = require_readlink_equal(dev, run_root, "public run root", prefix_real + "/" + series["run_id"])
    ws_real = require_readlink_equal(dev, ws, "public workspace", root_real + "/workspace")
    if bundle.get("prefixReal") != prefix_real or bundle.get("workspaceReal") != ws_real or bundle.get("runRootReal") != root_real:
        raise common.Blocked("workspace realpath changed since prepare")
    expected_owner = dict(bundle.get("owner") or {})
    required_owner = {
        "seriesId": series["seriesId"],
        "run_id": series["run_id"],
        "nonce": series["nonce"],
        "package": series["packageName"],
        "serial": series["serial"],
        "apkSha256": series["apkSha256"],
        "workspace": ws,
        "createdBy": "ds6_app_runner",
    }
    if any(expected_owner.get(key) != value for key, value in required_owner.items()):
        raise common.InputRejected("prepared bundle ownership payload does not match this series")
    if not isinstance(expected_owner.get("createdAt"), str) or not expected_owner["createdAt"]:
        raise common.InputRejected("prepared bundle ownership payload has no createdAt")
    for path in (ws + "/.ds6-owner.json", run_root + "/.ds6-owner.json"):
        got = read_owner(dev, path)
        if got != expected_owner:
            raise common.InputRejected(
                "workspace ownership marker missing/foreign at %r (mode=%s)" % (path, mode)
            )
    evidence = {
        "workspace": ws,
        "workspaceReal": ws_real,
        "runRoot": run_root,
        "runRootReal": root_real,
        "prefixReal": prefix_real,
        "ownerSha256": common.sha256_bytes(json.dumps(expected_owner, sort_keys=True).encode()),
        "mode": mode,
    }
    return evidence


def write_text_shell(dev, path, text):
    dev.shell("cat > " + shlex.quote(path), stdin=text.encode("utf-8"))


def push_file(dev, local, remote):
    proc = dev.run(["push", local, remote])
    if proc.returncode != 0:
        raise common.Blocked("adb push failed (%d): %s" % (proc.returncode, remote))


def push_workspace_file(dev, local, remote):
    push_file(dev, local, remote)
    want = common.sha256_file(local)
    got = sha_device_shell(dev, remote)
    if got != want:
        raise common.Blocked("workspace file readback hash mismatch: %s" % remote)
    return want


# ------------------------------------------------------------------ App private files


def app_files(dev):
    return common.app_files_root(dev)


def extension_paths(dev):
    files = app_files(dev)
    ext_dir = files + "/pihome/extensions"
    return files, ext_dir, ext_dir + "/" + EXTENSION_NAME


def prepare_extension(dev, fixture_name):
    """Push the fixture extension without ever overwriting a pre-existing fixed-name file."""
    files, ext_dir, ext_path = extension_paths(dev)
    listing_raw = run_as_text(dev, "ls -1 %s 2>/dev/null || true" % shlex.quote(ext_dir))
    pre_listing = [line for line in listing_raw.splitlines() if line.strip()]
    pre_hashes = {}
    for name in pre_listing:
        pre_hashes[name] = sha_device_run_as(dev, ext_dir + "/" + name)
    ext_dir_created = False
    created = run_as_text(dev, "test -d %s && echo yes || echo no" % shlex.quote(ext_dir)).strip()
    if created != "yes":
        dev.run_as("mkdir -p " + shlex.quote(ext_dir))
        ext_dir_created = True
    if EXTENSION_NAME in pre_listing:
        raise common.Blocked(
            "pre-existing fixed-name extension %r must not be overwritten; move it away first"
            % EXTENSION_NAME
        )
    local = os.path.join(FIXTURE, fixture_name)
    with open(local, "rb") as f:
        data = f.read()
    dev.run_as("cat > " + shlex.quote(ext_path), stdin=data)
    want = common.sha256_bytes(data)
    got = sha_device_run_as(dev, ext_path)
    if got != want:
        raise common.Blocked("fixture extension readback hash mismatch")
    settings = sha_device_run_as(dev, files + "/pihome/settings.json")
    readback = run_as_text(dev, "cat %s" % shlex.quote(ext_path))
    if common.sha256_bytes(readback.encode("utf-8")) not in (want, common.sha256_bytes(data)):
        pass  # binary/text compare already covered by sha256sum above
    return {
        "extensionPath": ext_path,
        "extensionSha256": want,
        "extensionCreated": True,
        "extensionsDir": ext_dir,
        "extensionsDirCreated": ext_dir_created,
        "preExistingExtensions": pre_listing,
        "preExistingExtensionHashes": pre_hashes,
        "pihomeSettingsSha256Before": settings,
    }


def verify_extension_state(dev, bundle):
    ext_path = bundle.get("extensionPath")
    if ext_path != extension_paths(dev)[2]:
        raise common.InputRejected("app bundle extension path is not the fixed probe extension")
    got = sha_device_run_as(dev, ext_path)
    if got is None:
        raise common.Blocked("fixture extension is missing")
    if got != bundle.get("extensionSha256"):
        raise common.Blocked("fixture extension bytes changed since prepare (not ours any more)")
    return {"extensionPath": ext_path, "extensionSha256": got}


# ------------------------------------------------------------------ events / process


def list_processes(dev):
    raw = shell_text(dev, "ps -A -o PID,PPID,NAME 2>/dev/null || ps -A 2>/dev/null || true")
    rows = []
    for line in raw.splitlines():
        parts = line.split()
        if len(parts) < 2 or not parts[0].isdigit():
            continue
        rows.append({"pid": int(parts[0]), "ppid": int(parts[1]) if parts[1].isdigit() else None})
    return rows


def is_app_parent(command, package):
    parts = (command or "").split()
    return bool(parts) and (parts[0] == package or parts[0].startswith(package + ":"))


def find_engine_processes(dev, app_uid, package):
    accepted = []
    rejected = []
    for row in list_processes(dev):
        pid = row["pid"]
        identity = pid_mod.read_identity(dev, pid)
        if not identity:
            continue
        cmdline = identity.get("cmdline") or ""
        if "pi-apk/dist/bundle/cli.js" not in cmdline or "--mode rpc" not in cmdline:
            continue
        if identity.get("uid") != app_uid:
            rejected.append({"pid": pid, "reason": "uid", "uid": identity.get("uid")})
            continue
        try:
            parent_pid = int(identity.get("ppid") or 0)
        except (TypeError, ValueError):
            parent_pid = 0
        parent_cmdline = run_as_text(
            dev, "cat /proc/%d/cmdline 2>/dev/null || true" % parent_pid
        ).replace("\x00", " ").strip()
        if not is_app_parent(parent_cmdline, package):
            rejected.append(
                {"pid": pid, "reason": "parent-not-app", "parentCmdline": parent_cmdline[:200]}
            )
            continue
        identity["parentCmdline"] = parent_cmdline
        accepted.append(identity)
    if not accepted:
        raise common.Blocked(
            "no App-engine process found (expected the engine child of the App process). "
            "Start the App engine through the App UI before capture; standalone CLI engines do not qualify. "
            "rejected=%r" % (rejected,)
        )
    if len(accepted) > 1:
        raise common.Blocked(
            "multiple App-engine candidates; refuse to guess: %r"
            % [row["pid"] for row in accepted]
        )
    return accepted[0], rejected


def read_event_bytes(dev, path):
    return shell_bytes(dev, "cat %s 2>/dev/null || true" % shlex.quote(path))


def event_log_size(dev, path):
    raw = shell_text(dev, "wc -c %s 2>/dev/null || echo 0" % shlex.quote(path)).strip()
    try:
        return int(raw.split()[0])
    except (ValueError, IndexError):
        return 0


def parse_bound_events(raw, identity, series, expected_boundary=0, first_must_be_start=True):
    if len(raw) < expected_boundary:
        raise events_mod.EventLogError(
            "event log shrank below the prepared boundary (%d < %d)" % (len(raw), expected_boundary)
        )
    sliced = raw[expected_boundary:]
    events = []
    for index, line in enumerate(sliced.decode("utf-8", "replace").splitlines()):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except ValueError:
            raise events_mod.EventLogError(
                "non-JSON app event line at offset %d: %r" % (index, line[:160])
            )
        if event.get("run_id") != identity["run_id"]:
            raise events_mod.EventLogError(
                "event run_id %r does not belong to this stage run %r (stale/foreign log)"
                % (event.get("run_id"), identity["run_id"])
            )
        if event.get("nonce") != identity["nonce"]:
            raise events_mod.EventLogError("event nonce does not match this stage nonce")
        if event.get("series_id") not in (None, series["seriesId"]):
            raise events_mod.EventLogError("event series id %r is not this series" % (event.get("series_id"),))
        events.append(event)
    if not events:
        raise common.Blocked("no run-bound events after the prepared boundary")
    seqs = [event.get("seq") for event in events]
    if any(not isinstance(seq, int) for seq in seqs) or seqs != sorted(seqs) or len(set(seqs)) != len(seqs):
        raise events_mod.EventLogError("event seq is not strictly increasing/unique")
    if first_must_be_start and events[0].get("type") != "fixture_start":
        raise events_mod.EventLogError(
            "first event after the boundary must be fixture_start, got %r" % (events[0].get("type"),)
        )
    return events, len(raw)


def write_events_host(out_dir, name, raw):
    path = os.path.join(out_dir, name)
    with open(path, "wb") as f:
        f.write(raw)
    return {"path": os.path.basename(path), "bytes": len(raw), "sha256": common.sha256_bytes(raw)}


# ------------------------------------------------------------------ screenshots / dumps / UI


def png_meta(data):
    width, height = common.png_size(data)
    return {"width": width, "height": height, "sha256": common.sha256_bytes(data), "bytes": len(data)}


BOUNDS_RE = re.compile(r"\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]")


def _bounds(node):
    raw = node.get("bounds") or ""
    match = BOUNDS_RE.search(raw)
    if not match:
        return None
    x1, y1, x2, y2 = (int(match.group(i)) for i in range(1, 5))
    return {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "width": max(0, x2 - x1), "height": max(0, y2 - y1)}


def _node_text(node):
    parts = [node.get("text") or "", node.get("content-desc") or ""]
    return "\n".join(part for part in parts if part)


def _tool_aliases(name):
    aliases = {name, name.replace("_", " "), name.replace("_", "-")}
    return {alias.lower() for alias in aliases}


def ui_card_checks(dump_xmls, tools, display):
    """A tool card must be a real node with bounds, matched injectively.

    The leader counterexample (one plain text node listing all names) fails: a node that
    contains more than one tool name is unusable, and names must map to 13 distinct nodes.
    """
    aliases = {name: _tool_aliases(name) for name in tools}
    matched_nodes = {}
    all_node_count = 0
    failure_texts = []
    screen_area = None
    if isinstance(display, dict) and isinstance(display.get("screenshot"), list) and len(display["screenshot"]) == 2:
        screen_area = int(display["screenshot"][0]) * int(display["screenshot"][1])
    for xml_index, xml_text in enumerate(dump_xmls):
        try:
            root = ET.fromstring(xml_text)
        except ET.ParseError as exc:
            raise common.Blocked("uiautomator dump is not parseable XML: %r" % (exc,))
        for node in root.iter("node"):
            all_node_count += 1
            text = _node_text(node)
            if "执行失败" in text:
                failure_texts.append({"dump": xml_index, "text": text[:200]})
            semantic = node.get("content-desc") or ""
            label = re.match(r"^工具 (.+?)，执行成功(?:，|$)", semantic)
            hits = [name for name, names in aliases.items() if label and label.group(1).lower() in names]
            bounds = _bounds(node)
            if not hits:
                continue
            if len(hits) != 1:
                # A node carrying several tool names is a text blob, not one card per tool.
                continue
            if not bounds or bounds["width"] <= 0 or bounds["height"] <= 0:
                continue
            if screen_area and bounds["width"] * bounds["height"] >= screen_area * 0.9:
                continue
            name = hits[0]
            matched_nodes.setdefault(name, []).append(
                {"dump": xml_index, "class": node.get("class") or "", "bounds": bounds, "text": text[:200]}
            )
    # One distinct usable node per tool: choose the first match per tool and require 13 tools.
    cards = {}
    for name in tools:
        nodes = matched_nodes.get(name) or []
        if nodes:
            cards[name] = nodes[0]
    missing = sorted(set(tools) - set(cards))
    checks = {
        "allToolCardsInUi": not missing,
        "toolCardsFound": sorted(cards),
        "missingToolCards": missing,
        "toolCardNodeCount": len(cards),
        "uiNodesScanned": all_node_count,
        "noFailureBadge": not failure_texts,
        "failureTexts": failure_texts,
    }
    return checks


def saved_artifact(out_dir, name):
    if not isinstance(name, str) or not name or "/" in name or "\\" in name or name in (".", ".."):
        raise common.InputRejected("capture artifact must be a local filename")
    root = os.path.realpath(out_dir)
    path = os.path.realpath(os.path.join(root, name))
    if os.path.dirname(path) != root:
        raise common.InputRejected("capture artifact escapes the evidence directory")
    return path


def verify_saved_png(out_dir, entry, display):
    name = entry.get("file")
    if not name:
        raise common.InputRejected("capture screenshot record has no file")
    path = saved_artifact(out_dir, name)
    if not os.path.isfile(path):
        raise common.InputRejected("captured screenshot file is missing: %s" % name)
    with open(path, "rb") as f:
        data = f.read()
    meta = png_meta(data)
    if meta["sha256"] != entry.get("sha256"):
        raise common.InputRejected("captured screenshot bytes changed on disk: %s" % name)
    if [meta["width"], meta["height"]] != [entry.get("width"), entry.get("height")]:
        raise common.InputRejected("captured screenshot size record mismatch: %s" % name)
    expected = display.get("screenshot") if isinstance(display, dict) else None
    if not (isinstance(expected, list) and len(expected) == 2):
        raise common.InputRejected("capture has no display size")
    allowed = {tuple(expected), tuple(reversed(expected))}
    if (meta["width"], meta["height"]) not in allowed:
        raise common.InputRejected(
            "screenshot %s is %dx%d, not the current display %r"
            % (name, meta["width"], meta["height"], expected)
        )
    return meta


def verify_dump_files(out_dir, entry):
    name = entry.get("file")
    if not name:
        raise common.InputRejected("capture dump record has no local file")
    path = saved_artifact(out_dir, name)
    if not os.path.isfile(path):
        raise common.InputRejected("captured dump file is missing on host: %s" % name)
    with open(path, "rb") as f:
        data = f.read()
    if common.sha256_bytes(data) != entry.get("sha256"):
        raise common.InputRejected("captured dump bytes changed on disk: %s" % name)
    if len(data) != entry.get("bytes"):
        raise common.InputRejected("captured dump size record mismatch: %s" % name)
    return data


# ------------------------------------------------------------------ prepare


def load_fixture_bytes(name):
    with open(os.path.join(FIXTURE, name), "rb") as f:
        return f.read()


def stage_prepare(dev, exp, series, args):
    out = os.path.abspath(args.out)
    fresh = bool(args.fresh_label)
    if fresh and series.get("fixture") != "fresh":
        raise common.InputRejected("fresh label requires a fresh series (prepare --series-fresh)")
    if not fresh and series.get("fixture") != "matrix":
        raise common.InputRejected("matrix prepare cannot run on a fresh series")
    label = args.fresh_label
    if fresh:
        if label not in ("A", "B", "C"):
            raise common.InputRejected("--fresh-label must be A, B or C")
        if args.fresh_stage != {"A": "defer", "B": "observe", "C": "verify"}[label]:
            raise common.InputRejected("fresh stage does not match A/B/C sequence")
    bundle_path = os.path.join(out, "app-bundle.json")
    bundle = None
    if os.path.isfile(bundle_path):
        with open(bundle_path, encoding="utf-8") as f:
            bundle = json.load(f)
        if bundle.get("seriesId") != series["seriesId"]:
            raise common.InputRejected("existing bundle belongs to another series")
        verify_public_workspace(dev, series, bundle, "prepare")
        verify_extension_state(dev, bundle)
        if not fresh:
            raise common.InputRejected("matrix series was already prepared; use a new output directory")
    if bundle is None:
        if fresh and label != "A":
            raise common.InputRejected("fresh label %r needs label A to prepare the workspace first" % label)
        if not fresh and os.path.isfile(bundle_path):
            raise common.InputRejected("bundle exists but is unreadable")
        _, _, fixed_extension = extension_paths(dev)
        if run_as_text(dev, "test -e %s && echo yes || echo no" % shlex.quote(fixed_extension)).strip() == "yes":
            raise common.Blocked("pre-existing fixed-name extension must not be overwritten")
        prepared = prepare_public_workspace(dev, series, out)
        events_path = prepared["workspace"] + "/device-events.jsonl"
        dev.shell("rm -f " + shlex.quote(events_path))
        for name in FIXTURE_FILES:
            push_workspace_file(dev, os.path.join(FIXTURE, name), prepared["workspace"] + "/" + name)
        write_text_shell(dev, prepared["workspace"] + "/" + SERIES_ID_FILE, series["seriesId"] + "\n")
        fixture_name = "fresh-faux.ts" if fresh else "matrix-faux.ts"
        extension = prepare_extension(dev, fixture_name)
        bundle = {
            "classification": "FACT",
            "seriesId": series["seriesId"],
            "runId": series["run_id"],
            "nonce": series["nonce"],
            "fixture": "fresh" if fresh else "matrix",
            "workspace": prepared["workspace"],
            "workspaceReal": prepared["workspaceReal"],
            "runRoot": prepared["runRoot"],
            "runRootReal": prepared["runRootReal"],
            "prefixReal": prepared["prefixReal"],
            "owner": prepared["owner"],
            "extensionPath": extension["extensionPath"],
            "extensionSha256": extension["extensionSha256"],
            "extensionCreated": True,
            "extensionsDir": extension["extensionsDir"],
            "extensionsDirCreated": extension["extensionsDirCreated"],
            "preExistingExtensions": extension["preExistingExtensions"],
            "preExistingExtensionHashes": extension["preExistingExtensionHashes"],
            "pihomeSettingsSha256Before": extension["pihomeSettingsSha256Before"],
            "eventsBoundary": 0,
            "captureDir": out,
            "fixtureFiles": {name: common.sha256_file(os.path.join(FIXTURE, name)) for name in FIXTURE_FILES},
        }
        common.save_json(bundle_path, bundle)
    # per-stage identity (matrix: series identity; fresh: new independent run identity)
    if fresh:
        prior = [name for name in ("A", "B", "C") if name in series.get("labels", {})]
        if label in prior:
            raise common.InputRejected("fresh label %r was already prepared for this series" % label)
        if label != "A":
            previous = {"B": "A", "C": "B"}[label]
            if not series.get("labels", {}).get(previous, {}).get("captured"):
                raise common.Blocked(
                    "previous fresh run %r has not been captured; capture it before preparing %r"
                    % (previous, label)
                )
        identity = common.new_stage_identity(series, label=label, fresh_stage=args.fresh_stage)
        ws = bundle["workspace"]
        write_text_shell(dev, ws + "/run-id.txt", identity["run_id"] + "\n")
        write_text_shell(dev, ws + "/run-nonce.txt", identity["nonce"] + "\n")
        write_text_shell(dev, ws + "/" + FRESH_STAGE_FILE, args.fresh_stage + "\n")
        boundary = event_log_size(dev, ws + "/device-events.jsonl")
        identity["boundary"] = boundary
        identity["eventsBytesAtPrepare"] = boundary
        series["labels"][label] = identity
        common.save_series(series)
        result = {
            "verdict": "PASS",
            "seriesId": series["seriesId"],
            "label": label,
            "stage": args.fresh_stage,
            "runId": identity["run_id"],
            "nonceSha256": common.sha256_bytes(identity["nonce"].encode()),
            "boundary": boundary,
            "workspace": ws,
        }
    else:
        identity = common.new_stage_identity(series)
        ws = bundle["workspace"]
        # The App fixture cannot receive engine env vars, so the series identity is also
        # written into the controlled workspace for the fixture to bind its events to.
        write_text_shell(dev, ws + "/run-id.txt", identity["run_id"] + "\n")
        write_text_shell(dev, ws + "/run-nonce.txt", identity["nonce"] + "\n")
        result = {
            "verdict": "PASS",
            "seriesId": series["seriesId"],
            "runId": identity["run_id"],
            "nonceSha256": common.sha256_bytes(identity["nonce"].encode()),
            "workspace": ws,
        }
    result["bundle"] = bundle_path
    result["steps"] = [
        "App: 设置 → 工作区 → 选择 " + bundle["workspace"] + "（必须是 workspace 子目录本身，不是 run 根）",
        "App: 新建会话并启动引擎（fixture 自驱；不要切前台）",
        "DS6: --stage capture（同一 --out；截图后按提示 --stage confirm-visual）",
        "DS6: --stage verify（纯离线）",
        "DS6: --stage cleanup",
    ]
    return result


# ------------------------------------------------------------------ capture


def stage_capture(dev, exp, series, args):
    out = os.path.abspath(args.out)
    bundle_path = os.path.join(out, "app-bundle.json")
    if not os.path.isfile(bundle_path):
        raise common.InputRejected("no app bundle; run --stage prepare first")
    with open(bundle_path, encoding="utf-8") as f:
        bundle = json.load(f)
    ownership = verify_public_workspace(dev, series, bundle, "capture")
    extension = verify_extension_state(dev, bundle)
    label = args.fresh_label
    if series.get("fixture") == "fresh":
        if label not in ("A", "B", "C"):
            raise common.InputRejected("fresh series capture needs --fresh-label A|B|C")
        identity = series.get("labels", {}).get(label)
        if not identity:
            raise common.Blocked("fresh label %r was not prepared" % label)
        stage_dir = os.path.join(out, label)
    else:
        if label:
            raise common.InputRejected("matrix series does not accept --fresh-label")
        identity = common.new_stage_identity(series)
        stage_dir = out
    os.makedirs(stage_dir, exist_ok=True)
    capture_id = common.new_run_id()
    app_uid = run_as_text(dev, "id -u").strip()
    if not app_uid.isdigit():
        raise common.Blocked("cannot read App uid through run-as")
    engine, rejected = find_engine_processes(dev, app_uid, exp["packageName"])
    pending_path = os.path.join(stage_dir, "app-capture-pending.json")
    confirm_path = os.path.join(stage_dir, VISUAL_CONFIRM)
    if os.path.isfile(pending_path) and os.path.isfile(confirm_path):
        with open(pending_path, encoding="utf-8") as f:
            pending = json.load(f)
        if pending.get("seriesId") != series["seriesId"] or pending.get("runId") != identity["run_id"]:
            raise common.InputRejected("pending capture evidence belongs to another series/run")
        confirm = load_visual_confirm(stage_dir, pending)
        apply_visual_confirmation(pending, confirm)
        pending["visualConfirmed"] = True
        pending["visualConfirmation"] = confirm
        common.save_json(os.path.join(stage_dir, "app-capture.json"), pending)
        if label:
            series["labels"][label]["captured"] = True
            common.save_series(series)
        return {
            "verdict": "PASS",
            "capture": os.path.join(stage_dir, "app-capture.json"),
            "visualConfirmed": True,
            "adoptedPendingEvidence": True,
            "captureId": pending.get("captureId"),
            "screenshots": len(pending.get("screenshots") or []),
            "dumps": len(pending.get("dumps") or []),
            "eventCount": pending.get("eventCount"),
        }
    ws = bundle["workspace"]
    events_path = ws + "/device-events.jsonl"
    display = {}
    screenshots = []
    dumps = []
    foreground_checks = []
    deadline = time.time() + float(args.timeout)
    interval = float(args.interval)
    final_seen = False
    last_events_raw = b""
    dump_index = 0
    events_boundary = int(identity.get("boundary") or bundle.get("eventsBoundary") or 0)
    while time.time() < deadline:
        time.sleep(interval)
        foreground = common.require_foreground(dev, exp["packageName"])
        foreground_checks.append({"at": time.time(), "ok": exp["packageName"] in foreground,
                                  "raw": foreground[:300]})
        if exp["packageName"] not in foreground:
            raise common.Blocked("App left the foreground during capture (no input is sent)")
        shot = shell_bytes(dev, "screencap -p")
        meta = png_meta(shot)
        shot_name = "shot-%02d.png" % (len(screenshots) + 1)
        with open(os.path.join(stage_dir, shot_name), "wb") as f:
            f.write(shot)
        screenshots.append({"file": shot_name, **meta})
        wm = shell_text(dev, "wm size").strip()
        match = re.search(r"(\d+)x(\d+)", wm)
        if match is None or {meta["width"], meta["height"]} != {int(match[1]), int(match[2])}:
            raise common.Blocked("capture screenshot size does not match the current display")
        display = {"wmSize": wm, "screenshot": [meta["width"], meta["height"]]}
        dump_index += 1
        remote = bundle["runRoot"] + "/dump-%02d.xml" % dump_index
        dev.shell("rm -f " + shlex.quote(remote))
        dump_proc = dev.shell("uiautomator dump " + shlex.quote(remote) + " >/dev/null 2>&1")
        local_name = "dump-%02d.xml" % dump_index
        local_path = os.path.join(stage_dir, local_name)
        if os.path.exists(local_path):
            os.remove(local_path)
        pull_proc = dev.run(["pull", remote, local_path])
        if dump_proc.returncode != 0 or pull_proc.returncode != 0:
            raise common.Blocked(
                "uiautomator dump/pull failed (dump exit %d, pull exit %d)"
                % (dump_proc.returncode, pull_proc.returncode)
            )
        if not os.path.isfile(local_path):
            raise common.Blocked("adb pull did not create the local dump file: %s" % local_name)
        with open(local_path, "rb") as f:
            dump_bytes = f.read()
        if not dump_bytes.strip():
            raise common.Blocked("pulled UI dump file is empty")
        try:
            ET.fromstring(dump_bytes)
        except ET.ParseError:
            raise common.Blocked("pulled UI dump file is not parseable XML")
        dumps.append(
            {
                "index": dump_index,
                "remote": remote,
                "file": local_name,
                "bytes": len(dump_bytes),
                "sha256": common.sha256_bytes(dump_bytes),
            }
        )
        last_events_raw = read_event_bytes(dev, events_path)
        try:
            parsed, current_size = parse_bound_events(
                last_events_raw, identity, series, events_boundary
            )
        except common.Blocked:
            parsed = None
        if parsed:
            types = [event.get("type") for event in parsed]
            if "fixture_final" in types:
                final_seen = True
                break
    if not final_seen:
        raise common.Blocked(
            "no run-bound fixture_final for %r within %.0fs; capture evidence saved"
            % (identity["run_id"], float(args.timeout))
        )
    events_meta = write_events_host(stage_dir, "device-events.jsonl", last_events_raw)
    parsed, current_size = parse_bound_events(last_events_raw, identity, series, events_boundary)
    start = parsed[0].get("data") or {}
    if start.get("pid") != engine["pid"]:
        raise common.Blocked(
            "run-bound fixture pid %r is not the captured App engine pid %r"
            % (start.get("pid"), engine["pid"])
        )
    evidence = {
        "classification": "FACT",
        "evidenceChannel": "app_engine_service",
        "seriesId": series["seriesId"],
        "runId": identity["run_id"],
        "nonce": identity["nonce"],
        "captureId": capture_id,
        "label": identity.get("label"),
        "freshStage": identity.get("freshStage"),
        "fixture": series["fixture"],
        "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "ownership": ownership,
        "extension": extension,
        "engineProcess": {
            "pid": engine["pid"],
            "ppid": engine.get("ppid"),
            "uid": engine.get("uid"),
            "starttime": engine.get("starttime"),
            "cmdline": engine.get("cmdline"),
            "parentCmdline": engine.get("parentCmdline"),
        },
        "rejectedEngineCandidates": rejected,
        "foregroundChecks": foreground_checks,
        "display": display,
        "screenshots": screenshots,
        "dumps": dumps,
        "eventsFile": events_meta,
        "eventsBoundary": events_boundary,
        "eventsBytes": current_size,
        "eventCount": len(parsed),
        "parse": "downloaded XML file via adb pull; pull stdout is never used as XML",
        "visualConfirmed": False,
    }
    common.save_json(os.path.join(stage_dir, "app-capture.json"), evidence)
    if series.get("fixture") == "fresh":
        series["labels"][label]["captureId"] = capture_id
        series["labels"][label]["eventsBytesAtCapture"] = current_size
        common.save_series(series)
    request = visual_request(stage_dir, evidence)
    confirm = load_visual_confirm(stage_dir, evidence)
    if confirm is None:
        common.save_json(os.path.join(stage_dir, "app-capture-pending.json"), evidence)
        common.save_json(os.path.join(stage_dir, VISUAL_REQUEST), request)
        return {
            "verdict": "AWAITING_VISUAL_CONFIRM",
            "capture": os.path.join(stage_dir, "app-capture.json"),
            "visualConfirmRequest": os.path.join(stage_dir, VISUAL_REQUEST),
            "screenshots": [s["file"] for s in screenshots],
            "next": "view the saved PNGs, then run --stage confirm-visual --visual-note '...' --seen-sha <sha...>",
        }
    apply_visual_confirmation(evidence, confirm)
    evidence["visualConfirmed"] = True
    evidence["visualConfirmation"] = confirm
    common.save_json(os.path.join(stage_dir, "app-capture.json"), evidence)
    if label:
        series["labels"][label]["captured"] = True
        common.save_series(series)
    return {
        "verdict": "PASS",
        "capture": os.path.join(stage_dir, "app-capture.json"),
        "captureId": capture_id,
        "enginePid": engine["pid"],
        "screenshots": len(screenshots),
        "dumps": len(dumps),
        "eventCount": len(parsed),
    }


def visual_request(stage_dir, evidence):
    return {
        "classification": "FACT",
        "seriesId": evidence["seriesId"],
        "runId": evidence["runId"],
        "nonce": evidence["nonce"],
        "label": evidence.get("label"),
        "screenshots": [
            {"file": shot["file"], "sha256": shot["sha256"],
             "width": shot["width"], "height": shot["height"]}
            for shot in evidence["screenshots"]
        ],
        "dumps": [{"file": dump["file"], "sha256": dump["sha256"]} for dump in evidence["dumps"]],
        "instruction": "Open each saved screenshot, confirm the 13-card/App state visually, then "
                       "run --stage confirm-visual with the exact sha list.",
    }


def load_visual_confirm(stage_dir, evidence):
    path = os.path.join(stage_dir, VISUAL_CONFIRM)
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as f:
        confirm = json.load(f)
    expected = visual_request(stage_dir, evidence)
    problems = []
    for key in ("seriesId", "runId", "nonce"):
        if confirm.get(key) != expected.get(key):
            problems.append(key)
    if confirm.get("viewed") is not True:
        problems.append("viewed")
    if not isinstance(confirm.get("note"), str) or len(confirm.get("note", "").strip()) < 8:
        problems.append("note")
    seen = confirm.get("screenshotShas")
    want = [shot["sha256"] for shot in expected["screenshots"]]
    if not isinstance(seen, list) or sorted(seen) != sorted(want):
        problems.append("screenshotShas")
    for shot in evidence["screenshots"]:
        verify_saved_png(stage_dir, shot, evidence.get("display") or {})
    if problems:
        raise common.InputRejected("visual confirmation does not match this capture: %r" % problems)
    return confirm


def apply_visual_confirmation(evidence, confirm):
    evidence["visualConfirmed"] = True
    evidence["visualConfirmation"] = confirm


def stage_confirm_visual(dev, exp, series, args):
    out = os.path.abspath(args.out)
    label = args.fresh_label
    stage_dir = os.path.join(out, label) if (series.get("fixture") == "fresh" and label) else out
    request_path = os.path.join(stage_dir, VISUAL_REQUEST)
    if not os.path.isfile(request_path):
        raise common.InputRejected("no pending visual request at %s" % request_path)
    with open(request_path, encoding="utf-8") as f:
        request = json.load(f)
    if request.get("seriesId") != series["seriesId"]:
        raise common.InputRejected("visual request belongs to another series")
    if series.get("fixture") == "fresh":
        identity = series.get("labels", {}).get(label or "")
        if not identity:
            raise common.InputRejected("fresh label not prepared")
        if request.get("runId") != identity["run_id"]:
            raise common.InputRejected("visual request belongs to another fresh run")
    else:
        if request.get("runId") != series["run_id"]:
            raise common.InputRejected("visual request belongs to another run")
    if not args.visual_note or len(args.visual_note.strip()) < 8:
        raise common.InputRejected("--visual-note must describe what was actually seen")
    actual = []
    for shot in request.get("screenshots", []):
        path = saved_artifact(stage_dir, shot["file"])
        if not os.path.isfile(path):
            raise common.InputRejected("screenshot %s is missing; cannot confirm" % shot["file"])
        with open(path, "rb") as f:
            data = f.read()
        meta = png_meta(data)
        if meta["sha256"] != shot["sha256"]:
            raise common.InputRejected("screenshot %s changed on disk" % shot["file"])
        actual.append(meta["sha256"])
    seen = list(args.seen_sha or [])
    if sorted(seen) != sorted(actual):
        raise common.InputRejected(
            "--seen-sha does not match the actual screenshot bytes (%d vs %d)"
            % (len(set(seen)), len(actual))
        )
    confirm = {
        "classification": "FACT",
        "seriesId": request["seriesId"],
        "runId": request["runId"],
        "nonce": request["nonce"],
        "label": request.get("label"),
        "viewed": True,
        "note": args.visual_note.strip(),
        "screenshotShas": actual,
        "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    common.save_json(os.path.join(stage_dir, VISUAL_CONFIRM), confirm)
    return {"verdict": "PASS", "confirmation": os.path.join(stage_dir, VISUAL_CONFIRM),
            "screenshots": len(actual)}


# ------------------------------------------------------------------ verify


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def check_engine_binding(capture, events, package, exp):
    first = events[0]
    data = first.get("data") or {}
    engine = capture.get("engineProcess") or {}
    checks = {
        "eventPidMatchesEngine": isinstance(data.get("pid"), int) and data.get("pid") == engine.get("pid"),
        "enginePidReal": isinstance(engine.get("pid"), int) and engine.get("pid") > 1,
        "engineStarttimeMatchesEvent": bool(data.get("starttime"))
        and str(data.get("starttime")) == str(engine.get("starttime")),
        "engineCmdlineIsRpc": "--mode rpc" in (engine.get("cmdline") or "")
        and "pi-apk/dist/bundle/cli.js" in (engine.get("cmdline") or ""),
        "eventCmdlineMatchesProc": (data.get("cmdline") or "").strip() == (engine.get("cmdline") or "").strip(),
        "engineUidMatchesEvent": str(data.get("uid", "")).isdigit() and data.get("uid") == engine.get("uid"),
        "engineIsChildOfAppProcess": is_app_parent(engine.get("parentCmdline"), package),
        "engineParentIsNotShellOnly": (engine.get("parentCmdline") or "").strip() not in ("", "/system/bin/sh", "sh"),
    }
    checks["all"] = all(checks.values())
    return checks


def check_event_series(events, series):
    problems = []
    for event in events:
        if event.get("run_id") != series["run_id"]:
            problems.append("run_id")
            break
    if not all(event.get("series_id") in (None, series["seriesId"]) for event in events):
        problems.append("series_id")
    return {"ok": not problems, "problems": problems}


def verify_matrix(exp, series, out):
    bundle_path = os.path.join(out, "app-bundle.json")
    if not os.path.isfile(bundle_path):
        raise common.InputRejected("no app bundle")
    bundle = load_json(bundle_path)
    capture_path = os.path.join(out, "app-capture.json")
    if not os.path.isfile(capture_path):
        raise common.InputRejected("no app capture")
    capture = load_json(capture_path)
    checks = {}
    if bundle.get("seriesId") != series["seriesId"] or capture.get("seriesId") != series["seriesId"]:
        raise common.InputRejected("bundle/capture do not belong to the verified series")
    if bundle.get("runId") != series["run_id"] or capture.get("runId") != series["run_id"]:
        raise common.InputRejected("bundle/capture run id is not the prepared series identity")
    identity = {"run_id": series["run_id"], "nonce": series["nonce"]}
    raw = (capture.get("events") or "").encode("utf-8")
    if capture.get("eventsFile"):
        host_events = saved_artifact(out, capture["eventsFile"].get("path", ""))
        if not os.path.isfile(host_events):
            raise common.InputRejected("captured events host file missing")
        with open(host_events, "rb") as f:
            raw = f.read()
        if common.sha256_bytes(raw) != capture["eventsFile"].get("sha256"):
            raise common.InputRejected("captured events host file bytes changed on disk")
    events, _size = parse_bound_events(
        raw, identity, series, int(capture.get("eventsBoundary") or 0)
    )
    engine_checks = check_engine_binding(capture, events, exp["packageName"], exp)
    checks.update({"engine:" + key: value for key, value in engine_checks.items() if key != "all"})
    checks["engineIsChildOfAppProcess"] = engine_checks["engineIsChildOfAppProcess"]
    checks["engineIsChildOfAppProcessIsNotTautological"] = engine_checks["all"]
    checks["eventSeriesBound"] = check_event_series(events, series)["ok"]
    checks["captureIdPresent"] = isinstance(capture.get("captureId"), str) and len(capture["captureId"]) > 8
    checks["ownershipReread"] = bool((capture.get("ownership") or {}).get("ownerSha256"))
    checks["extensionBound"] = (capture.get("extension") or {}).get("extensionSha256") == bundle.get("extensionSha256")

    display = capture.get("display") or {}
    screenshots = capture.get("screenshots") or []
    checks["screenshotCount"] = len(screenshots) >= 1
    png_ok = True
    png_problems = []
    try:
        for entry in screenshots:
            verify_saved_png(out, entry, display)
    except (common.InputRejected, common.Blocked) as exc:
        png_ok = False
        png_problems.append(str(exc))
    checks["screenshotsExistAndPngSizeMatch"] = png_ok
    checks["screenshotProblems"] = png_problems
    dumps = capture.get("dumps") or []
    dump_xmls = []
    dump_ok = True
    dump_problems = []
    for entry in dumps:
        try:
            dump_xmls.append(verify_dump_files(out, entry))
        except common.InputRejected as exc:
            dump_ok = False
            dump_problems.append(str(exc))
    checks["dumpFilesReadBack"] = dump_ok and bool(dump_xmls)
    checks["dumpProblems"] = dump_problems
    card_checks = ui_card_checks(dump_xmls, TOOL_NAMES, display) if dump_xmls else {
        "allToolCardsInUi": False,
        "toolCardsFound": [],
        "missingToolCards": sorted(TOOL_NAMES),
        "toolCardNodeCount": 0,
        "uiNodesScanned": 0,
        "noFailureBadge": False,
        "failureTexts": [],
    }
    checks["allToolCardsInUi"] = card_checks["allToolCardsInUi"]
    checks["noFailureBadge"] = card_checks["noFailureBadge"]
    checks["visualConfirmed"] = capture.get("visualConfirmed") is True
    confirm = load_visual_confirm(out, capture) or {}
    checks["visualConfirmationBound"] = (
        bool(confirm) and confirm == capture.get("visualConfirmation")
        and confirm.get("viewed") is True
        and sorted(confirm.get("screenshotShas") or []) == sorted(shot["sha256"] for shot in screenshots)
    )
    matrix = events_mod.verify_matrix(events, load_initial_sha(series, bundle))
    checks["matrix"] = matrix["verdict"] == "PASS"
    blocking = [
        key for key, value in checks.items()
        if isinstance(value, bool) and key not in ("engine:all",)
    ]
    hard_fail = [key for key in blocking if not checks[key]]
    verdict = "PASS" if not hard_fail and matrix["verdict"] == "PASS" else (
        "UNKNOWN" if matrix["verdict"] == "UNKNOWN" else "FAILED"
    )
    result = {
        "classification": "FACT",
        "evidenceChannel": "app_engine_service",
        "seriesId": series["seriesId"],
        "runId": series["run_id"],
        "captureId": capture.get("captureId"),
        "checks": checks,
        "engineChecks": engine_checks,
        "ui": card_checks,
        "matrix": matrix,
        "failedChecks": hard_fail,
        "verdict": verdict,
    }
    common.save_json(os.path.join(out, "app-verify.json"), result)
    return result


def load_initial_sha(series, bundle):
    fixture_dir = FIXTURE
    return common.sha256_file(os.path.join(fixture_dir, "sample.initial.ts"))


def verify_fresh(exp, series, out):
    checks = {}
    runs = []
    problems = []
    for label in ("A", "B", "C"):
        stage_dir = os.path.join(out, label)
        capture_path = os.path.join(stage_dir, "app-capture.json")
        if not os.path.isfile(capture_path):
            problems.append("missing capture for %s" % label)
            continue
        capture = load_json(capture_path)
        identity = series.get("labels", {}).get(label)
        if not identity:
            problems.append("missing prepared identity for %s" % label)
            continue
        if capture.get("runId") != identity["run_id"]:
            raise common.InputRejected("capture %s does not match its prepared run identity" % label)
        if capture.get("seriesId") != series["seriesId"]:
            raise common.InputRejected("capture %s does not belong to this series" % label)
        raw = (capture.get("events") or "").encode("utf-8")
        if capture.get("eventsFile"):
            host_events = saved_artifact(stage_dir, capture["eventsFile"].get("path", ""))
            with open(host_events, "rb") as f:
                raw = f.read()
            if common.sha256_bytes(raw) != capture["eventsFile"].get("sha256"):
                raise common.InputRejected("events file for %s changed on disk" % label)
        identity_for_parse = {"run_id": identity["run_id"], "nonce": identity["nonce"]}
        events, _size = parse_bound_events(
            raw, identity_for_parse, series, int(identity.get("boundary") or 0)
        )
        display = capture.get("display") or {}
        shots = capture.get("screenshots") or []
        checks["run" + label + ":screenshots"] = bool(shots)
        for shot in shots:
            verify_saved_png(stage_dir, shot, display)
        dump_xmls = [verify_dump_files(stage_dir, entry) for entry in capture.get("dumps") or []]
        cards = ui_card_checks(dump_xmls, FRESH_TOOLS, display)
        checks["run" + label + ":cards"] = cards["allToolCardsInUi"]
        confirm = load_visual_confirm(stage_dir, capture)
        checks["run" + label + ":visualConfirmed"] = bool(confirm) and capture.get("visualConfirmed") is True and confirm == capture.get("visualConfirmation")
        first = events[0]
        checks["run" + label + ":engineBound"] = check_engine_binding(capture, events, exp["packageName"], exp)["all"]
        if not all(
            checks.get("run" + label + ":" + key, True)
            for key in ("cards", "screenshots", "visualConfirmed", "engineBound")
        ):
            problems.append("capture evidence failed for %s" % label)
        session = next((e for e in events if e.get("type") == "session_start"), None)
        session_data = (session or {}).get("data") or {}
        runs.append(
            {
                "label": label,
                "pid": (first.get("data") or {}).get("pid"),
                "events": events,
                "piLensHome": session_data.get("piLensHome"),
                "workspace": session_data.get("cwd"),
            }
        )
    if problems:
        checks["capturesComplete"] = False
        result = {"classification": "FACT", "verdict": "FAILED", "checks": checks, "problems": problems}
        common.save_json(os.path.join(out, "app-verify-fresh.json"), result)
        return result
    checks["capturesComplete"] = True
    fresh = events_mod.verify_fresh(runs, load_initial_sha(series, None))
    result = {
        "classification": "FACT",
        "evidenceChannel": "app_engine_service",
        "seriesId": series["seriesId"],
        "checks": checks,
        "fresh": fresh,
        "verdict": fresh["verdict"] if all(v for k, v in checks.items() if isinstance(v, bool)) else "FAILED",
    }
    common.save_json(os.path.join(out, "app-verify-fresh.json"), result)
    return result


def bundle_workspace(out):
    with open(os.path.join(out, "app-bundle.json"), encoding="utf-8") as f:
        return json.load(f)["workspace"]


def bundle_pi_lens_home(series):
    return public_workspace(series).rsplit("/workspace", 1)[0] + "/pihome/pi-lens-state"


# ------------------------------------------------------------------ cleanup


def stage_cleanup(dev, exp, series, args):
    out = os.path.abspath(args.out)
    bundle_path = os.path.join(out, "app-bundle.json")
    if not os.path.isfile(bundle_path):
        raise common.InputRejected("no app bundle; nothing proven to clean")
    bundle = load_json(bundle_path)
    ownership = verify_public_workspace(dev, series, bundle, "cleanup")
    ws = bundle["workspace"]
    run_root = bundle["runRoot"]
    checks = {"ownershipReread": True, "workspaceRealpath": ownership["workspaceReal"] == bundle.get("workspaceReal")}
    dump_paths = removed_dump_paths(out, run_root)
    symlinks = shell_text(dev, "find %s -type l 2>/dev/null | head -20" % shlex.quote(ws)).strip()
    checks["noSymlinksInWorkspace"] = not symlinks
    checks["workspaceUnownedFree"] = shell_text(
        dev, "test -d %s && echo yes || echo no" % shlex.quote(ws)
    ).strip() == "yes"
    _, ext_dir, ext_path = extension_paths(dev)
    checks["extensionPathFixed"] = bundle.get("extensionPath") == ext_path
    ext_sha = sha_device_run_as(dev, ext_path)
    checks["extensionStillOurs"] = ext_sha == bundle.get("extensionSha256")
    if not all(checks.values()):
        result = {
            "classification": "FACT",
            "verdict": "BLOCKED",
            "checks": checks,
            "reason": "safety checks failed; no destructive command was issued",
        }
        common.save_json(os.path.join(out, "app-cleanup.json"), result)
        return result
    # Extension: only the file this runner created, and only if its bytes are unchanged.
    dev.run_as("rm -f " + shlex.quote(ext_path))
    checks["fixtureExtensionGone"] = sha_device_run_as(dev, ext_path) is None
    listing = [
        line for line in run_as_text(dev, "ls -1 %s 2>/dev/null || true" % shlex.quote(ext_dir)).splitlines()
        if line.strip()
    ]
    checks["extensionsBackToPreState"] = sorted(listing) == sorted(bundle.get("preExistingExtensions") or [])
    if bundle.get("extensionsDirCreated"):
        remaining = run_as_text(dev, "ls -1A %s 2>/dev/null || true" % shlex.quote(ext_dir)).strip()
        if not remaining:
            dev.run_as("rmdir " + shlex.quote(ext_dir))
    checks["settingsUnchanged"] = (
        sha_device_run_as(dev, app_files(dev) + "/pihome/settings.json")
        == bundle.get("pihomeSettingsSha256Before")
    )
    # Workspace: delete only this runner-created tree, after the re-read above.
    for dump in dump_paths:
        dev.shell("rm -f " + shlex.quote(dump))
    dev.shell("rm -rf " + shlex.quote(ws))
    checks["workspaceGone"] = shell_text(dev, "test ! -e %s && echo gone || echo present" % shlex.quote(ws)).strip() == "gone"
    dev.shell("rm -f " + shlex.quote(run_root + "/.ds6-owner.json"))
    listing_root = shell_text(dev, "ls -1A %s 2>/dev/null || true" % shlex.quote(run_root)).strip()
    if not listing_root:
        dev.shell("rmdir " + shlex.quote(run_root))
    checks["runRootGone"] = shell_text(dev, "test ! -e %s && echo gone || echo present" % shlex.quote(run_root)).strip() == "gone"
    checks["prefixPreserved"] = shell_text(
        dev, "test -d %s && echo yes || echo no" % shlex.quote(USER_WS_PREFIX)
    ).strip() == "yes"
    result = {
        "classification": "FACT",
        "runId": series["run_id"],
        "seriesId": series["seriesId"],
        "checks": checks,
        "verdict": "PASS" if all(checks.values()) else "FAILED",
    }
    common.save_json(os.path.join(out, "app-cleanup.json"), result)
    return result


def removed_dump_paths(out, run_root):
    path = os.path.join(out, "app-capture.json")
    paths = []
    if os.path.isfile(path):
        capture = load_json(path)
        paths.extend(dump.get("remote") for dump in capture.get("dumps") or [] if dump.get("remote"))
    for label in ("A", "B", "C"):
        path = os.path.join(out, label, "app-capture.json")
        if os.path.isfile(path):
            capture = load_json(path)
            paths.extend(dump.get("remote") for dump in capture.get("dumps") or [] if dump.get("remote"))
    pattern = re.compile(re.escape(run_root) + r"/dump-[0-9]+\.xml")
    if any(not isinstance(path, str) or not pattern.fullmatch(path) for path in paths):
        raise common.InputRejected("capture cleanup path is not this run's own UI dump")
    return sorted(set(paths))


# ------------------------------------------------------------------ CLI


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ds6_app_runner")
    parser.add_argument("--adb")
    parser.add_argument("--expect", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--report", required=True)
    parser.add_argument(
        "--stage",
        required=True,
        choices=["prepare", "capture", "confirm-visual", "verify", "verify-fresh", "cleanup"],
    )
    parser.add_argument("--series-fresh", action="store_true", help="prepare a fresh A/B/C series")
    parser.add_argument("--fresh-label", choices=["A", "B", "C"])
    parser.add_argument("--fresh-stage", choices=list(ALLOWED_FRESH_STAGES))
    parser.add_argument("--interval", type=float, default=6.0)
    parser.add_argument("--timeout", type=float, default=420.0)
    parser.add_argument("--visual-note")
    parser.add_argument("--seen-sha", action="append", default=[])
    args = parser.parse_args(argv)
    result = {
        "classification": "FACT",
        "stage": "app-" + args.stage,
        "evidenceChannel": "app_engine_service",
        "verdict": None,
    }
    code = 0
    try:
        exp = common.load_expect(args.expect)
        if exp["candidateApkKind"] != "debug":
            raise common.Blocked(
                "App deep workflow needs the debug candidate (run-as); formal candidates are "
                "install/startup smoke only"
            )
        series_path = os.path.join(os.path.abspath(args.out), common.SERIES_FILE)
        if args.stage == "prepare":
            if os.path.isfile(series_path):
                series = common.load_series(
                    args.out, exp,
                    fixture=("fresh" if args.series_fresh else None),
                    fresh=(True if args.series_fresh else None),
                )
            else:
                series = common.make_series(
                    exp, args.out,
                    fixture=("fresh" if args.series_fresh else "matrix"),
                    fresh=bool(args.series_fresh),
                )
            if args.series_fresh and not series.get("fresh"):
                raise common.InputRejected("--series-fresh conflicts with the prepared matrix series")
        elif args.stage in ("verify", "verify-fresh"):
            series = common.load_series(args.out, exp)
        else:
            series = common.load_series(args.out, exp)
        if args.fresh_stage and not args.fresh_label:
            raise common.InputRejected("--fresh-stage requires --fresh-label")
        if args.stage == "prepare" and args.fresh_label and not args.series_fresh and not series.get("fresh"):
            raise common.InputRejected("--fresh-label requires --series-fresh on the first prepare")
    except common.InputRejected as exc:
        result["verdict"] = "REJECTED_INPUT"
        result["error"] = str(exc)
        common.save_json(args.report, result)
        print(json.dumps(result, ensure_ascii=False, indent=1))
        return common.InputRejected.exit_code
    try:
        if args.stage in ("prepare", "capture", "confirm-visual", "cleanup"):
            adb = common.find_adb(args.adb)
            run = common.make_run("app-" + args.stage, os.path.dirname(os.path.abspath(args.report)), exp)
            dev = common.Device(adb, exp["serial"], exp["packageName"], run["outDir"])
            pre = common.preflight(dev, exp, run, os.path.join(run["outDir"], "preflight.json"))
            result["preflight"] = {"verdict": pre["verdict"], "runId": pre["runId"]}
            result["deviceRunId"] = run["run_id"]
        else:
            dev = None
        if args.stage == "prepare":
            result.update(stage_prepare(dev, exp, series, args))
        elif args.stage == "capture":
            result.update(stage_capture(dev, exp, series, args))
        elif args.stage == "confirm-visual":
            result.update(stage_confirm_visual(dev, exp, series, args))
        elif args.stage == "verify":
            result.update(verify_matrix(exp, series, os.path.abspath(args.out)))
        elif args.stage == "verify-fresh":
            result.update(verify_fresh(exp, series, os.path.abspath(args.out)))
        else:
            result.update(stage_cleanup(dev, exp, series, args))
        if result.get("verdict") is None:
            result["verdict"] = "FAILED"
            result["error"] = "stage returned no verdict"
    except common.InputRejected as exc:
        result["verdict"] = "REJECTED_INPUT"
        result["error"] = str(exc)
    except common.Blocked as exc:
        result["verdict"] = "BLOCKED"
        result["error"] = str(exc)
    except events_mod.EventLogError as exc:
        result["verdict"] = "REJECTED_INPUT"
        result["error"] = str(exc)
    except Exception as exc:  # noqa: BLE001
        result["verdict"] = "FAILED"
        result["error"] = repr(exc)
    common.save_json(args.report, result)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    verdict = result.get("verdict")
    if verdict == "PASS":
        return 0
    if verdict == "AWAITING_VISUAL_CONFIRM":
        return EXIT_AWAITING_VISUAL_CONFIRM
    if verdict == "REJECTED_INPUT":
        return common.InputRejected.exit_code
    return 3


if __name__ == "__main__":
    sys.exit(main())
