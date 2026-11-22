"""SIMULATED device world for no-device tests.  NOT device evidence.

Nodes imitate the archived AndroidCLI shape and archived UI descriptions:
  - tool cards: android.view.View content-desc "工具 c1_multi，执行成功/失败，耗时 ..s\n入参: {...}\n<output>[Image: ...]"
  - assistant body: android.view.View with non-empty text
  - buttons: android.widget.Button content-desc 发送/停止生成/probe-c1-r2
  - nav: clickable android.view.View content-desc 引擎/会话/聊天/设置
Whatever the fixture produces here is invented for control-flow testing; the
archived files under fixtures/ are the shape authority and are asserted separately.
"""
from __future__ import annotations

import hashlib
import json
import os
import re

ARCHIVED_CARD_STYLE = "工具 c1_multi，执行{terminal}，耗时 {duration}s\n入参: {{   \"label\": \"{label}\",   \"mode\": \"{mode}\" }}\n{output}"
IMAGE_NOTE = "[Image: original 4096x2048, displayed at 2000x1000. Multiply coordinates by 2.05 to map from this image to the original.]"
ABORT_IMAGE = "图片 · image/png · 约 45.2 KB（点图放大）"
ASSISTANT_FINAL = {"success": "C1 final success", "error": "C1 final error", "large": "C1 final large"}


def _node(cls, text="", desc="", clickable=False, focused=False, bounds="[0,0][10,10]"):
    inter = []
    if clickable:
        inter.append("CLICKABLE")
    if focused:
        inter.append("FOCUSED")
    inter.append("FOCUSABLE")
    return {"class": cls, "text": text, "content-desc": desc, "bounds": bounds,
            "interactions": inter, "state": []}


def _bounds(x1, y1, x2, y2):
    return "[%d,%d][%d,%d]" % (x1, y1, x2, y2)


class FakeWorld:
    def __init__(self, config, **opts):
        self.cfg = config
        self.opts = opts
        self.page = "chat"
        self.composer = ""
        self.cards = []          # list of raw desc strings
        self.assistant = []      # assistant body texts
        self.session_users = []  # prompt texts
        self.tool_calls = []     # (id, label, mode)
        self.model = opts.get("model", config.get("fakeModel"))
        self.provider = opts.get("provider", config.get("fakeProvider"))
        self.stop_visible = False
        self.running = None
        self.polls_since_send = 0
        self.scrolled_away = False
        self.engine_state = "running" if opts.get("engine_running", True) else "stopped"
        self.terminal_after_polls = int(opts.get("terminal_after_polls", 1))
        self.both_navs = opts.get("both_navs", True)
        self.size = tuple(opts.get("size", config.get("screenshotSizes", [[1440, 3168]])[0]))
        self.fail_layouts = int(opts.get("fail_layouts", 0))
        self.layout_calls = 0
        self.tap_calls = []
        self.sends = []
        self.user_ts = []
        self.writes = []
        self.include_images = opts.get("include_images", True)
        self.missing_final = opts.get("missing_final", False)
        self.never_finish = opts.get("never_finish", False)
        self.reuse_old_cards = opts.get("reuse_old_cards", False)
        self.error_b_final = opts.get("error_b_final", False)
        self.abort_zero_images = opts.get("abort_zero_images", False)
        self.sessions_path = "files/pihome/sessions/--data-data-com.pipocket.pipoc.debug-files--/2026-11-05T04-46-59-161Z_01a1aa08-1658-723f-adf4-a83910207250.jsonl"
        self.pending_layout = None
        self.pending_png = None

    # ------------------------------------------------------------ UI content
    def _card_desc(self, label, mode, terminal, output, image=True):
        out = output
        if image and self.include_images:
            out = out + (ABORT_IMAGE if mode == "abort" else IMAGE_NOTE)
        return ARCHIVED_CARD_STYLE.format(terminal="成功" if terminal == "success" else "失败",
                                          duration="6.0", label=label, mode=mode,
                                          output=out if out.endswith("\n") else out + "\n")[:-1]

    def _make_round_cards(self, mode):
        built = []
        if mode == "abort":
            for label in "ABC":
                terminal = "error"
                output = "partial-%s-3" % label
                desc = self._card_desc(label, "abort", terminal, output,
                                       image=not self.abort_zero_images)
                built.append(desc)
        elif mode == "error":
            for label in "ABC":
                if label == "B":
                    output = "partial-B-3"
                    if self.error_b_final:
                        output = "FINAL-B"
                    built.append(self._card_desc(label, "error", "error", output))
                else:
                    built.append(self._card_desc(label, "error", "success", "FINAL-%s" % label))
        else:
            for label in "ABC":
                built.append(self._card_desc(label, mode, "success", "FINAL-%s" % label))
        return built

    def _layout_payload(self):
        nodes = []
        if self.page == "engine":
            nodes.append(_node("android.view.View", desc="引擎", bounds=_bounds(0, 2808, 360, 3040)))
            nodes.append(_node("android.view.View", desc="EngineService 只管进程生命周期",
                               bounds=_bounds(0, 100, 1440, 300)))
            status = "引擎运行中" if self.engine_state == "running" else "引擎已停止"
            nodes.append(_node("android.view.View", desc=status, bounds=_bounds(0, 300, 1440, 500)))
            action = "停止引擎" if self.engine_state == "running" else "启动引擎"
            nodes.append(_node("android.view.View", desc=action, clickable=True, bounds=_bounds(0, 600, 400, 700)))
            nodes.append(_node("android.view.View", desc="强制重启", clickable=True, bounds=_bounds(500, 600, 900, 700)))
            for label, x1 in (("引擎", 0), ("会话", 360), ("聊天", 720), ("设置", 1080)):
                nodes.append(_node("android.view.View", desc=label, clickable=True,
                                   bounds=_bounds(x1, 2808, x1 + 360, 3040)))
            return {"windows": [{"type": "APPLICATION", "bounds": "[0,0][1440,3168]",
                                 "content": nodes, "layer": 0, "window-title": "PiPoC"}]}
        # chat page
        if self.composer and not self.stop_visible:
            nodes.append(_node("android.widget.EditText", text=self.composer, clickable=True,
                               focused=True, bounds=_bounds(0, 2500, 1200, 2600)))
        else:
            nodes.append(_node("android.widget.EditText", bounds=_bounds(0, 2500, 1200, 2600)))
        nodes.append(_node("android.widget.Button", desc=config_title(self.cfg), clickable=True,
                           bounds=_bounds(16, 396, 399, 488)))
        nodes.append(_node("android.widget.Button", desc="probe-c1-r2", clickable=True,
                           bounds=_bounds(16, 396, 399, 488)))
        nodes.append(_node("android.view.View", desc="思考 关", clickable=True, bounds=_bounds(420, 396, 700, 488)))
        if self.stop_visible:
            nodes.append(_node("android.widget.Button", desc="停止生成", clickable=True,
                               bounds=_bounds(1204, 2488, 1348, 2632)))
        else:
            nodes.append(_node("android.widget.Button", desc="发送",
                               clickable=bool(self.composer), bounds=_bounds(1204, 2488, 1348, 2632)))
        nodes.append(_node("android.widget.Button", desc="添加附件", clickable=True,
                           bounds=_bounds(1000, 2488, 1180, 2632)))
        render_cards = list(self.cards)
        if self.running:
            for label in "ABC":
                output = "partial-%s-3" % label
                desc = ("工具 c1_multi，运行中\nc1_multi\n运行中 · 6.0s\n"
                        "入参: {   \"label\": \"%s\",   \"mode\": \"%s\" }\n%s" % (label, self.running, output))
                if self.include_images and not self.abort_zero_images:
                    desc = desc + "\n" + (ABORT_IMAGE if self.running == "abort" else IMAGE_NOTE)
                render_cards.append(desc)
        for i, desc in enumerate(render_cards):
            nodes.append(_node("android.view.View", desc=desc,
                               bounds=_bounds(56, 524 + i * 300, 1384, 524 + i * 300 + 280)))
        for i, text in enumerate(self.assistant):
            nodes.append(_node("android.view.View", text=text,
                               bounds=_bounds(56, 1500 + i * 100, 800, 1500 + i * 100 + 40)))
        if self.scrolled_away:
            nodes.append(_node("android.view.View", desc="回到底部（恢复自动跟随）", clickable=True,
                               bounds=_bounds(400, 2000, 1000, 2100)))
        nodes.append({"class": "android.widget.ScrollView", "text": "", "content-desc": "",
                      "bounds": _bounds(0, 524, 1440, 1512),
                      "interactions": ["SCROLLABLE", "FOCUSABLE"], "state": []})
        for label, x1 in (("团队\n3", 686), ("引擎", 0), ("会话", 360), ("聊天", 720), ("设置", 1080)):
            if label == "聊天" and not self.both_navs:
                continue
            nodes.append(_node("android.view.View", desc=label, clickable=True,
                               bounds=_bounds(x1, 2808, x1 + 360, 3040)))
        return {"windows": [{"type": "APPLICATION", "bounds": "[0,0][1440,3168]",
                             "content": nodes, "layer": 0, "window-title": "PiPoC"}]}

    # ------------------------------------------------------------ session jsonl
    def _ts_iso(self, ms):
        import datetime
        return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"

    def _session_jsonl(self):
        rows = [{"type": "session", "version": "3",
                 "id": "01a1aa08-1658-723f-adf4-a83910207250",
                 "timestamp": "2026-11-05T04:46:59.161Z", "cwd": "/data/data/%s/files" % self.cfg["package"]},
                {"type": "model_change", "id": "1feff5a2", "parentId": None,
                 "timestamp": "2026-11-05T04:46:59.614Z", "provider": self.provider, "modelId": self.model},
                {"type": "thinking_level_change", "id": "f06791f1", "parentId": "1feff5a2",
                 "timestamp": "2026-11-05T04:46:59.614Z", "thinkingLevel": "off"}]
        for i, prompt in enumerate(self.session_users):
            ts = self._ts_iso(self.user_ts[i] if i < len(self.user_ts) else 0)
            rows.append({"type": "message", "id": "u%d" % i, "parentId": None,
                         "timestamp": ts,
                         "message": {"role": "user", "timestamp": ts,
                                     "content": [{"type": "text", "text": prompt}]}})
            calls = [tc for tc in self.tool_calls if tc[3] == i]
            if calls:
                ats = self._ts_iso((self.user_ts[i] if i < len(self.user_ts) else 0) + 200)
                rows.append({"type": "message", "id": "a%d" % i, "parentId": "u%d" % i,
                             "timestamp": ats,
                             "message": {"role": "assistant",
                                         "timestamp": ats,
                                         "content": [{"type": "text", "text": "C1 prefix " + calls[0][2]}]
                                         + [{"type": "toolCall", "id": tc[0], "name": "c1_multi",
                                             "arguments": {"label": tc[1], "mode": tc[2]}} for tc in calls]}})
            for mode, final in ASSISTANT_FINAL.items():
                if any(tc[2] == mode and tc[3] == i for tc in self.tool_calls) and not self.missing_final:
                    fts = self._ts_iso((self.user_ts[i] if i < len(self.user_ts) else 0) + 500)
                    rows.append({"type": "message", "id": "f%d%s" % (i, mode), "parentId": "a%d" % i,
                                 "timestamp": fts,
                                 "message": {"role": "assistant",
                                             "timestamp": fts,
                                             "content": [{"type": "text", "text": final}]}})
        return ("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n").encode("utf8")

    # ------------------------------------------------------------ adb handling
    def _tap(self, x, y):
        self.tap_calls.append((x, y))
        if self.page == "engine":
            if self.engine_state == "running" and abs(y - 650) < 200 and x < 400:
                self.engine_state = "stopped"
            elif self.engine_state == "stopped" and abs(y - 650) < 200 and x < 400:
                self.engine_state = "running"
            elif y > 2800:
                self.page = {"聊天": "chat", "引擎": "engine", "会话": "chat", "设置": "engine"}.get(
                    self._last_nav_from_x(x), "engine")
            return
        if y > 2800:
            label = self._last_nav_from_x(x)
            if label == "引擎":
                self.page = "engine"
            elif label in ("聊天", "会话"):
                self.page = "chat"
            return
        if abs(y - 2550) < 120 and x < 1200:
            return  # composer focus
        if abs(y - 2560) < 120 and x > 1150:
            if self.stop_visible:
                self._settle_abort()
            else:
                self._do_send()
            return
        if self.scrolled_away and abs(y - 2050) < 120:
            self.scrolled_away = False

    def _last_nav_from_x(self, x):
        if x < 360:
            return "引擎"
        if x < 720:
            return "会话"
        if x < 1080:
            return "聊天"
        return "设置"

    def _do_send(self):
        text = self.composer.strip()
        if not text:
            return
        m = re.search(r"C1R2 (success|error|abort|large)", text)
        if not m:
            return
        mode = m.group(1)
        self.sends.append((mode, text))
        if self.cfg.get("fixtureRequestLog") and not self.opts.get("suppress_fixture_log"):
            import datetime
            row = {"at": int(datetime.datetime.now().timestamp() * 1000), "mode": mode,
                   "serial": len(self.sends), "followup": False}
            with open(self.cfg["fixtureRequestLog"], "a", encoding="utf8", newline="\n") as f:
                f.write(json.dumps(row) + "\n")
        index = len(self.session_users)
        import time as _time
        self.user_ts.append(int(_time.time() * 1000))
        self.session_users.append(text)
        for label in "ABC":
            self.tool_calls.append(("c1-r2-%d-%s" % (index + 1, label), label, mode, index))
        self.composer = ""
        self.stop_visible = True
        self.running = mode
        self.polls_since_send = 0
        self.scrolled_away = False

    def _settle_abort(self):
        if self.running != "abort":
            return
        self.cards.extend(self._make_round_cards("abort"))
        self.stop_visible = False
        self.running = None

    def _advance(self):
        if not self.running:
            return
        self.polls_since_send += 1
        if self.never_finish:
            return
        if self.polls_since_send < self.terminal_after_polls:
            return
        mode = self.running
        if mode == "abort":
            return
        new = self._make_round_cards(mode)
        if self.reuse_old_cards:
            new = list(self.cards[:3])
        self.cards.extend(new)
        if mode != "abort" and not self.missing_final:
            self.assistant.append(ASSISTANT_FINAL[mode])
        self.stop_visible = False
        self.running = None

    def handler(self, argv):
        tail = argv[3:] if len(argv) > 3 else []
        if argv[0].endswith("android.exe"):
            self.layout_calls += 1
            target = None
            for i, part in enumerate(argv):
                if part == "--output":
                    target = argv[i + 1]
            if self.fail_layouts > 0:
                self.fail_layouts -= 1
                return {"exit": 1, "stderr": b"deliberate layout failure"}
            self._advance()
            payload = self._layout_payload()
            data = json.dumps(payload["windows"], ensure_ascii=False).encode("utf8")
            if target:
                def side(path=target, raw=data):
                    with open(path, "wb") as f:
                        f.write(raw)
                return {"exit": 0, "side_effect": side}
            return {"exit": 0}
        if not tail:
            return {"exit": 1, "stderr": b"empty adb tail"}
        cmd = tail[0]
        if cmd == "devices":
            return {"exit": 0, "stdout": (self.cfg["deviceSerial"] + "\tdevice\n").encode()}
        if cmd == "shell":
            return self._shell(tail[1:])
        if cmd == "pull":
            local = tail[2]
            content = b"FAKE-APK-DEFAULT"
            def side(path=local):
                with open(path, "wb") as f:
                    f.write(content)
            return {"exit": 0, "side_effect": side}
        if cmd == "exec-out":
            return self._exec_out(tail[1:])
        return {"exit": 1, "stderr": ("unknown adb tail " + str(tail)).encode()}

    def _shell(self, args):
        if args[:2] == ["dumpsys", "window"]:
            focus = "mCurrentFocus=Window{1 u0 %s/com.pipocket.pipocket.MainActivity}" % self.cfg["package"]
            return {"exit": 0, "stdout": (focus + "\n").encode()}
        if args[:3] == ["dumpsys", "input", "method"] or args[:2] == ["dumpsys", "input_method"]:
            return {"exit": 0, "stdout": b"mInputShown=%s\n" % (b"true" if self.composer else b"false")}
        if args[:2] == ["dumpsys", "meminfo"]:
            return {"exit": 0, "stdout": b"TOTAL PSS:   123456\n"}
        if args[:2] == ["pm", "path"]:
            return {"exit": 0, "stdout": ("package:/data/app/%s/base.apk\n" % self.cfg["package"]).encode()}
        if args[:3] == ["am", "force-stop"][:3] and args[0] == "am":
            return {"exit": 0}
        if args[:1] == ["am"] and "force-stop" in args:
            return {"exit": 0}
        if args[:1] == ["am"] and "start" in args:
            self.page = "chat"
            self.composer = ""
            return {"exit": 0}
        if args[:1] == ["settings"]:
            return {"exit": 0, "stdout": b"com.iflytek.inputmethod/.FlyIME\n"}
        if args[:1] == ["input"]:
            op = args[1] if len(args) > 1 else ""
            if op == "tap":
                self._tap(int(args[2]), int(args[3]))
                return {"exit": 0}
            if op == "text":
                self.composer = args[2].replace("%s", " ")
                return {"exit": 0}
            if op == "keyevent":
                code = args[2]
                if code == "KEYCODE_DEL":
                    self.composer = self.composer[:-1]
                elif code == "KEYCODE_MOVE_END":
                    pass
                return {"exit": 0}
            if op == "swipe":
                if not self.stop_visible:
                    self.scrolled_away = True
                return {"exit": 0}
            return {"exit": 1}
        return {"exit": 1, "stderr": ("unknown shell args " + str(args)).encode()}

    def _exec_out(self, args):
        if args[:2] == ["screencap", "-p"]:
            import struct
            w, h = self.size
            header = (b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + struct.pack(">II", w, h)
                      + b"\x08\x06\x00\x00\x00" + b"\x00" * 16)
            return {"exit": 0, "stdout": header}
        if args[:3] == ["run-as", self.cfg["package"], "sh"]:
            return {"exit": 0, "stdout": (self.sessions_path + "\n").encode()}
        if args[:3] == ["run-as", self.cfg["package"], "cat"]:
            return {"exit": 0, "stdout": self._session_jsonl()}
        return {"exit": 1, "stderr": ("unknown exec-out " + str(args)).encode()}


def config_title(cfg):
    return "PiPoC"