from pathlib import Path
import json

out=Path(__file__).resolve().parent
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
root=work/'candidate'
def edit(rel,old,new):
    p=root/rel;b=p.read_bytes();eol='\r\n' if b'\r\n' in b else '\n'
    a=old.replace('\n',eol).encode();c=new.replace('\n',eol).encode()
    assert b.count(a)==1,(rel,old[:90],b.count(a))
    p.write_bytes(b.replace(a,c))

common='ds6/ds6_common.py';app='ds6/ds6_app_runner.py'
edit(common,'''def require_foreground(dev, package):
    raw = dev.shell("dumpsys window | grep -E 'mCurrentFocus|mFocusedApp' | head -4")
    text = raw.stdout.decode("utf-8", "replace")
    if package not in text:''','''def require_foreground(dev, package):
    raw = dev.shell("dumpsys window | grep -E 'mCurrentFocus|mFocusedApp' | head -4")
    text = raw.stdout.decode("utf-8", "replace")
    lines = [line.strip() for line in text.splitlines() if re.match(r"mCurrentFocus\\s*=", line.strip())]
    match = re.search(r"\\bmCurrentFocus\\s*=\\s*Window\\{[^{}\\r\\n]*\\bu\\d+\\s+([A-Za-z0-9_.]+)/[^\\s{}]+\\s*\\}$", lines[0]) if len(lines) == 1 else None
    if raw.returncode != 0 or match is None or match.group(1) != package:''')
edit(app,'''def require_readlink_equal(dev, path, label):
    real = readlink(dev, path)
    if real != path:''','''def require_readlink_equal(dev, path, label, expected=None):
    real = readlink(dev, path)
    if real != (path if expected is None else expected):''')
edit(app,'''    prefix_real = require_readlink_equal(dev, prefix, "public probe prefix")''','''    storage_real = readlink(dev, "/sdcard")
    if not storage_real.startswith("/") or posixpath.normpath(storage_real) != storage_real:
        raise common.Blocked("public storage has no normalized canonical path")
    prefix_real = require_readlink_equal(dev, prefix, "public probe prefix", storage_real + "/Download/ds6-app-r1")''')
edit(app,'''    run_root_real = require_readlink_equal(dev, run_root, "public run root")
    ws_real = require_readlink_equal(dev, ws, "public workspace")''','''    run_root_real = require_readlink_equal(dev, run_root, "public run root", prefix_real + "/" + series["run_id"])
    ws_real = require_readlink_equal(dev, ws, "public workspace", run_root_real + "/workspace")''')
edit(app,'''    ws_real = require_readlink_equal(dev, ws, "public workspace")
    root_real = require_readlink_equal(dev, run_root, "public run root")
    prefix_real = require_readlink_equal(dev, USER_WS_PREFIX, "public probe prefix")
    if ws_real != expected_ws or root_real != expected_root:
        raise common.Blocked(
            "workspace real path drifted from the prepare-time value (%r/%r)" % (ws_real, root_real)
        )
    if bundle.get("workspaceReal") not in (None, ws_real) or bundle.get("runRootReal") not in (None, root_real):''','''    storage_real = readlink(dev, "/sdcard")
    if not storage_real.startswith("/") or posixpath.normpath(storage_real) != storage_real:
        raise common.Blocked("public storage has no normalized canonical path")
    prefix_real = require_readlink_equal(dev, USER_WS_PREFIX, "public probe prefix", storage_real + "/Download/ds6-app-r1")
    root_real = require_readlink_equal(dev, run_root, "public run root", prefix_real + "/" + series["run_id"])
    ws_real = require_readlink_equal(dev, ws, "public workspace", root_real + "/workspace")
    if bundle.get("prefixReal") != prefix_real or bundle.get("workspaceReal") != ws_real or bundle.get("runRootReal") != root_real:''')
edit(app,'''def find_engine_processes(dev, app_uid, package):''','''def is_app_parent(command, package):
    parts = (command or "").split()
    return bool(parts) and (parts[0] == package or parts[0].startswith(package + ":"))


def find_engine_processes(dev, app_uid, package):''')
edit(app,'''        if "app_process" not in parent_cmdline and package not in parent_cmdline:''','''        if not is_app_parent(parent_cmdline, package):''')
edit(app,'''            text_lower = text.lower()
            hits = [name for name, names in aliases.items() if any(alias in text_lower for alias in names)]''','''            semantic = node.get("content-desc") or ""
            label = re.match(r"^工具 (.+?)，执行成功(?:，|$)", semantic)
            hits = [name for name, names in aliases.items() if label and label.group(1).lower() in names]''')
edit(app,'''def verify_saved_png(out_dir, entry, display):''','''def saved_artifact(out_dir, name):
    if not isinstance(name, str) or not name or "/" in name or "\\\\" in name or name in (".", ".."):
        raise common.InputRejected("capture artifact must be a local filename")
    root = os.path.realpath(out_dir)
    path = os.path.realpath(os.path.join(root, name))
    if os.path.dirname(path) != root:
        raise common.InputRejected("capture artifact escapes the evidence directory")
    return path


def verify_saved_png(out_dir, entry, display):''')
edit(app,'''    path = os.path.join(out_dir, name)
    if not os.path.isfile(path):
        raise common.InputRejected("captured screenshot file is missing: %s" % name)''','''    path = saved_artifact(out_dir, name)
    if not os.path.isfile(path):
        raise common.InputRejected("captured screenshot file is missing: %s" % name)''')
edit(app,'''    path = os.path.join(out_dir, name)
    if not os.path.isfile(path):
        raise common.InputRejected("captured dump file is missing on host: %s" % name)''','''    path = saved_artifact(out_dir, name)
    if not os.path.isfile(path):
        raise common.InputRejected("captured dump file is missing on host: %s" % name)''')
edit(app,'''        if args.fresh_stage not in ALLOWED_FRESH_STAGES:
            raise common.InputRejected("--fresh-stage must be one of %r" % (ALLOWED_FRESH_STAGES,))''','''        if args.fresh_stage != {"A": "defer", "B": "observe", "C": "verify"}[label]:
            raise common.InputRejected("fresh stage does not match A/B/C sequence")''')
edit(app,'''        if bundle.get("seriesId") != series["seriesId"]:
            raise common.InputRejected("existing bundle belongs to another series")
    if bundle is None:''','''        if bundle.get("seriesId") != series["seriesId"]:
            raise common.InputRejected("existing bundle belongs to another series")
        verify_public_workspace(dev, series, bundle, "prepare")
        verify_extension_state(dev, bundle)
        if not fresh:
            raise common.InputRejected("matrix series was already prepared; use a new output directory")
    if bundle is None:''')
edit(app,'''        prepared = prepare_public_workspace(dev, series, out)''','''        _, _, fixed_extension = extension_paths(dev)
        if run_as_text(dev, "test -e %s && echo yes || echo no" % shlex.quote(fixed_extension)).strip() == "yes":
            raise common.Blocked("pre-existing fixed-name extension must not be overwritten")
        prepared = prepare_public_workspace(dev, series, out)''')
edit(app,'''        common.save_json(os.path.join(stage_dir, "app-capture.json"), pending)
        return {''','''        common.save_json(os.path.join(stage_dir, "app-capture.json"), pending)
        if label:
            series["labels"][label]["captured"] = True
            common.save_series(series)
        return {''')
edit(app,'''        foreground = shell_text(dev, "dumpsys window | grep -E 'mCurrentFocus|mFocusedApp' | head -4")''','''        foreground = common.require_foreground(dev, exp["packageName"])''')
edit(app,'''        display = {"wmSize": wm, "screenshot": [meta["width"], meta["height"]]}''','''        match = re.search(r"(\\d+)x(\\d+)", wm)
        if match is None or {meta["width"], meta["height"]} != {int(match[1]), int(match[2])}:
            raise common.Blocked("capture screenshot size does not match the current display")
        display = {"wmSize": wm, "screenshot": [meta["width"], meta["height"]]}''')
edit(app,'''        dump_proc = dev.shell("uiautomator dump " + shlex.quote(remote) + " >/dev/null 2>&1 || true")''','''        dump_proc = dev.shell("uiautomator dump " + shlex.quote(remote) + " >/dev/null 2>&1")''')
edit(app,'''        series["labels"][label]["captured"] = True
        series["labels"][label]["captureId"] = capture_id''','''        series["labels"][label]["captureId"] = capture_id''')
edit(app,'''    evidence["visualConfirmation"] = confirm
    common.save_json(os.path.join(stage_dir, "app-capture.json"), evidence)
    return {''','''    evidence["visualConfirmation"] = confirm
    common.save_json(os.path.join(stage_dir, "app-capture.json"), evidence)
    if label:
        series["labels"][label]["captured"] = True
        common.save_series(series)
    return {''')
edit(app,'''        path = os.path.join(stage_dir, shot["file"])''','''        path = saved_artifact(stage_dir, shot["file"])''')
edit(app,'''        "engineUidMatchesEvent": data.get("uid") == engine.get("uid"),
        "engineIsChildOfAppProcess": "app_process" in (engine.get("parentCmdline") or "")
        or package in (engine.get("parentCmdline") or ""),''','''        "engineUidMatchesEvent": str(data.get("uid", "")).isdigit() and data.get("uid") == engine.get("uid"),
        "engineIsChildOfAppProcess": is_app_parent(engine.get("parentCmdline"), package),''')
edit(app,'''        host_events = os.path.join(out, capture["eventsFile"].get("path", ""))''','''        host_events = saved_artifact(out, capture["eventsFile"].get("path", ""))''')
edit(app,'''    confirm = capture.get("visualConfirmation") or {}
    checks["visualConfirmationBound"] = (
        bool(confirm)''','''    confirm = load_visual_confirm(out, capture) or {}
    checks["visualConfirmationBound"] = (
        bool(confirm) and confirm == capture.get("visualConfirmation")''')
edit(app,'''            host_events = os.path.join(stage_dir, capture["eventsFile"].get("path", ""))''','''            host_events = saved_artifact(stage_dir, capture["eventsFile"].get("path", ""))''')
edit(app,'''        for shot in capture.get("screenshots") or []:
            verify_saved_png(stage_dir, shot, display)''','''        shots = capture.get("screenshots") or []
        checks["run" + label + ":screenshots"] = bool(shots)
        for shot in shots:
            verify_saved_png(stage_dir, shot, display)''')
edit(app,'''        checks["run" + label + ":visualConfirmed"] = capture.get("visualConfirmed") is True
        engine = capture.get("engineProcess") or {}''','''        confirm = load_visual_confirm(stage_dir, capture)
        checks["run" + label + ":visualConfirmed"] = bool(confirm) and capture.get("visualConfirmed") is True and confirm == capture.get("visualConfirmation")
        engine = capture.get("engineProcess") or {}''')
edit(app,'''        parent = engine.get("parentCmdline") or ""
        checks["run" + label + ":engineBound"] = (
            data.get("pid") == engine.get("pid")
            and str(data.get("starttime")) == str(engine.get("starttime"))
            and ("app_process" in parent or exp["packageName"] in parent)
        )''','''        checks["run" + label + ":engineBound"] = check_engine_binding(capture, events, exp["packageName"], exp)["all"]''')
edit(app,'''            for key in ("cards", "visualConfirmed", "engineBound")''','''            for key in ("cards", "screenshots", "visualConfirmed", "engineBound")''')
edit(app,'''    checks = {"ownershipReread": True, "workspaceRealpath": ownership["workspaceReal"] == ws}''','''    checks = {"ownershipReread": True, "workspaceRealpath": ownership["workspaceReal"] == bundle.get("workspaceReal")}
    dump_paths = removed_dump_paths(out, run_root)''')
edit(app,'''    for dump in removed_dump_paths(out):
        dev.shell("rm -f " + shlex.quote(dump))
    dev.shell("rm -rf " + shlex.quote(ws))''','''    for dump in dump_paths:
        dev.shell("rm -f " + shlex.quote(dump))
    dev.shell("rm -rf " + shlex.quote(ws))''')
edit(app,'''    for dump in removed_dump_paths(out):
        dev.shell("rm -f " + shlex.quote(dump))
    listing_root''','''    listing_root''')
edit(app,'''def removed_dump_paths(out):''','''def removed_dump_paths(out, run_root):''')
edit(app,'''    return paths


# ------------------------------------------------------------------ CLI''','''    pattern = re.compile(re.escape(run_root) + r"/dump-[0-9]+\\.xml")
    if any(not isinstance(path, str) or not pattern.fullmatch(path) for path in paths):
        raise common.InputRejected("capture cleanup path is not this run's own UI dump")
    return sorted(set(paths))


# ------------------------------------------------------------------ CLI''')
# Positive transport snapshots now use the real product semantic shape; names alone are
# deliberately retained by the audit probe as a negative.
support='tests/support/app_e2e.py'
edit(support,'''                '<node index="%d" text="%s" resource-id="com.pipocket.pipoc.debug:id/card%d" '
                'class="android.view.View" content-desc="" bounds="[40,%d][1040,%d]" />'
                % (index, name, index, y, y + 120)''','''                '<node index="%d" text="" resource-id="com.pipocket.pipoc.debug:id/card%d" '
                'class="android.view.View" content-desc="工具 %s，执行成功，耗时 0.1" bounds="[40,%d][1040,%d]" />'
                % (index, index, name, y, y + 120)''')
print(json.dumps({'updated':['ds6/ds6_common.py','ds6/ds6_app_runner.py','tests/support/app_e2e.py']}))
