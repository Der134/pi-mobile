"""Read-only replay of the real capture plus explicitly controlled negatives.

No device call, no temporary directory. One archived full native-window sample is
used in both before/after roles for parser testing; this does not establish actual
temporal frame stability. The parent must execute the new entry to collect that.
"""
import copy
import hashlib
import importlib.util
import json
import re
import struct
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parent
SCRIPT = OUT.parent / "files/scripts/collect-focused.py"
CAPTURE = Path("D:/PiAndroidTemp/workspaces/lead-tablet-collection-20261106-a")
spec = importlib.util.spec_from_file_location("focused_collector", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
inputs = {"focusBefore": CAPTURE / "logs/02-focus-before.stdout.txt",
          "focusAfter": CAPTURE / "logs/15-focus-after.stdout.txt",
          "nativeWindows": CAPTURE / "window-all.stdout.txt", "layout": CAPTURE / "layout-cli.json",
          "screenshot": CAPTURE / "logs/14-screencap.stdout.png", "priorReport": CAPTURE / "preflight.json"}
data = {key: path.read_bytes() for key, path in inputs.items()}
before, after = [data[x].decode("utf8") for x in ["focusBefore", "focusAfter"]]
windows = data["nativeWindows"].decode("utf8")
layout = json.loads(data["layout"])
package = mod.focus(before)["package"]
original = dict(package=package, before_text=before, after_text=after, windows_before=windows,
                windows_after=windows, layout=layout, image=data["screenshot"], required_exits=[0])
results = []


def case(name, expected, required_check=None, **changes):
    args = dict(original, **changes)
    record = mod.evaluate_binding(**args)
    assert record["machineReady"] == expected, (name, record)
    if required_check:
        assert record["checks"][required_check] is False, (name, required_check, record)
    results.append({"id": name, "classification": "REAL_INPUT_REPLAY" if expected else "CONTROLLED_NEGATIVE",
                    "expectedReady": expected, "actualReady": record["machineReady"],
                    "targetFailureCheck": required_check, "observation": record})


def change_native_block(transform):
    token = mod.focus(before)["token"]
    head = re.search(r"^\s*Window #\d+ Window\{" + token + r" [^\n]+\n", windows, re.M)
    tail = re.search(r"^\s*Window #\d+ Window\{", windows[head.end():], re.M)
    end = head.end() + tail.start() if tail else len(windows)
    return windows[:head.start()] + transform(windows[head.start():end]) + windows[end:]


case("real_capture_parser_replay_machine_ready_only", True)
case("foreign_foreground_before", False, "foregroundBeforeExactPackage", before_text=before.replace(package, "com.foreign.app"))
case("foreign_foreground_after", False, "foregroundAfterExactPackage", after_text=after.replace(package, "com.foreign.app"))
token = mod.focus(after)["token"]
case("changed_focus_token", False, "sameFocusTokenUserComponent", after_text=after.replace("Window{" + token, "Window{abcdef0"))
case("changed_focus_component", False, "sameFocusTokenUserComponent", after_text=after.replace("/com.pipocket.pipocket.MainActivity", "/com.pipocket.pipocket.OtherActivity"))
case("foreign_native_owner", False, "nativeOwnerBefore", windows_before=change_native_block(lambda s: s.replace("package=" + package, "package=com.foreign.app")))
owner = mod.native_window(windows, mod.focus(before))["ownerUid"]
case("changed_owner_uid", False, "sameNativeOwnerUid", windows_after=change_native_block(lambda s: s.replace("mOwnerUid=" + str(owner), "mOwnerUid=" + str(owner + 1))))
case("changed_native_frame", False, "nativeFramesStableAndMatchPng", windows_after=change_native_block(lambda s: s.replace(" frame=[0,0][2136,3200]", " frame=[0,0][2135,3200]")))
case("wrong_native_display", False, "nativeDisplayZero", windows_after=change_native_block(lambda s: s.replace("mDisplayId=0", "mDisplayId=1")))
case("invisible_native_window", False, "nativeWindowVisible", windows_after=change_native_block(lambda s: s.replace("isVisible=true", "isVisible=false")))
selected = next(w for w in layout if w.get("type") == "APPLICATION" and w.get("active") is True and w.get("focused") is True)
variant = copy.deepcopy(layout)
variant.append(copy.deepcopy(selected))
case("two_active_focused_application_windows", False, "singleActiveFocusedApplication", layout=variant)
variant = copy.deepcopy(layout)
target = next(w for w in variant if w.get("active") is True and w.get("focused") is True)
target["bounds"] = "[1,0][2136,3200]"
case("wrong_cli_bounds", False, "cliBoundsMatchNativeFrameAndPng", layout=variant)
variant = copy.deepcopy(layout)
target = next(w for w in variant if w.get("active") is True and w.get("focused") is True)
controller = next(w for w in variant if w.get("type") == "APPLICATION" and not w.get("active"))
controller["content"] = copy.deepcopy(target["content"])
target["content"] = target["content"][:7]
case("controller_30_nodes_cannot_fill_target_count", False, "nodeCountAtLeastEight", layout=variant)
variant = copy.deepcopy(layout)
target = next(w for w in variant if w.get("active") is True and w.get("focused") is True)
controller = next(w for w in variant if w.get("type") == "APPLICATION" and not w.get("active"))
controller.update(active=True, focused=True, content=copy.deepcopy(target["content"]))
target.update(active=False, focused=False)
case("controller_cannot_become_pipocket_by_nodes", False, "targetTitle", layout=variant)
for key, check in [("composer", "composer"), ("send", "send"), ("navigation", "navigation")]:
    variant = copy.deepcopy(layout)
    target = next(w for w in variant if w.get("active") is True and w.get("focused") is True)
    for node in target["content"]:
        if key == "composer" and node.get("class") == "android.widget.EditText":
            node["class"] = "android.view.View"
        if key == "send" and node.get("content-desc") == "发送":
            node["content-desc"] = "controlled removed send"
        if key == "navigation" and node.get("content-desc") in {"引擎", "会话", "聊天", "设置"}:
            node["content-desc"] = "controlled removed navigation"
    case("missing_" + key, False, check, layout=variant)
case("screenshot_truncated", False, "pngValid", image=data["screenshot"][:-3])
image = bytearray(data["screenshot"])
image[16:20] = struct.pack(">I", 2135)
image[29:33] = struct.pack(">I", zlib.crc32(image[12:29]) & 0xffffffff)
case("screenshot_wrong_dimensions", False, "expectedPhysicalScreenshotSize", image=bytes(image))
case("nonzero_required_command", False, "requiredCommandsExitZero", required_exits=[0, 7])
case("no_required_command_observations", False, "requiredCommandsExitZero", required_exits=[])
case("missing_focus", False, "sameFocusTokenUserComponent", before_text="mCurrentFocus=null")
case("missing_native_block", False, "nativeOwnerBefore", windows_before="")
case("missing_layout", False, "singleActiveFocusedApplication", layout=[])
assert mod.installed_path("package:/data/app/~~nonce==/test-pkg/base.apk\n") == "/data/app/~~nonce==/test-pkg/base.apk"
assert mod.installed_path("package:/data/app/../base.apk") is None
assert mod.installed_path("package:/data/app/a/base.apk\npackage:/data/app/a/split.apk") is None
assert mod.installed_path("package:/sdcard/base.apk") is None
prior = json.loads(data["priorReport"])
report = {"classification": "FACT: readonly parser replay and explicitly controlled negatives; NOT a new device collection",
          "scriptSha256": mod.sha(SCRIPT.read_bytes()), "noDeviceCalls": True, "noTemporaryDirectoryCreated": True,
          "realCaptureInputs": {k: {"path": str(inputs[k]), "sha256": mod.sha(v), "bytes": len(v)} for k, v in data.items()},
          "temporalLimit": "Only one full native windows sample was supplied and replayed in both roles. Fresh before/after windows, installed APK readback and command exits must come from parent execution, not this replay.",
          "baseline": {"package": package, "focusToken": token, "ownerUid": owner, "selectedAppNodes": len(selected["content"]),
                       "nativeXmlPreviousExits": {k: v.get("exit") for k, v in prior["commands"].items() if "uiautomator" in k}},
          "cases": results, "pathParserChecks": 4, "pass": all(r["expectedReady"] == r["actualReady"] for r in results)}
(OUT / "REPLAY-RESULT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
print(json.dumps({"pass": report["pass"], "cases": len(results), "scriptSha256": report["scriptSha256"], "realSelectedNodes": len(selected["content"])}))
