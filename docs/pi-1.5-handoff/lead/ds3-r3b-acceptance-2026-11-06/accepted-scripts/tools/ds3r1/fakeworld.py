"""SIMULATED device world for no-device tests.  NOT device evidence.

Nodes imitate the archived AndroidCLI shape and archived UI descriptions:
  - tool cards: android.view.View content-desc "工具 c1_multi，执行成功/失败，耗时 ..s\n入参: {...}\n<output>[Image: ...]"
  - assistant body: android.view.View with non-empty text
  - buttons: android.widget.Button content-desc 发送/停止生成/probe-c1-r2
  - nav: clickable android.view.View content-desc 引擎/会话/聊天/设置
Session files imitate the archived engine JSONL: header, model_change,
thinking_level_change, then a parentId chain of user/assistant messages.  The
current session file only appears after the first user message (pi persists on
first conversation entry), exactly like the engine; other session files can be
injected (decoys) for identity tests.  Whatever this fixture produces is invented
for control-flow testing; the archived files under fixtures/ are the shape
authority and are asserted separately.
"""
from __future__ import annotations

import base64
import datetime
import hashlib
import json
import os
import re
import struct

ARCHIVED_CARD_STYLE = '工具 c1_multi，执行{terminal}，耗时 {duration}s\n入参: {{   "label": "{label}",   "mode": "{mode}" }}\n{output}'
IMAGE_NOTE = "[Image: original 4096x2048, displayed at 2000x1000. Multiply coordinates by 2.05 to map from this image to the original.]"
ABORT_IMAGE = "图片 · image/png · 约 45.2 KB（点图放大）"
ASSISTANT_FINAL = {"success": "C1 final success", "error": "C1 final error", "large": "C1 final large"}
DEFAULT_SESSION_ID = "01a1aa08-1658-723f-adf4-a83910207250"
DEFAULT_SESSION_STAMP = "2026-11-05T04-46-59-161Z"


def session_slug(package: str) -> str:
    return "--data-data-" + package + "-files--"


def default_session_path(package: str) -> str:
    return "files/pihome/sessions/%s/%s_%s.jsonl" % (session_slug(package), DEFAULT_SESSION_STAMP,
                                                     DEFAULT_SESSION_ID)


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


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class FakeWorld:
    STATE_FIELDS = ("page", "composer", "cards", "assistant", "session_users", "tool_calls",
                    "model", "provider", "stop_visible", "running", "polls_since_send",
                    "scrolled_away", "engine_state", "layout_calls", "tap_calls", "sends",
                    "user_ts", "other_sessions", "session_path", "apk_content",
                    "chip_provider", "chip_wide", "probe_state", "local_probes",
                    # DS3-R1 additions: foreground window, simulated process identities,
                    # fixture metadata mode and fault-injection knobs for the new gates.
                    "foreground_pkg", "app_pid", "engine_pid", "last_engine_pid",
                    "engine_start_ticks", "engine_generation", "ps_mode", "decoy_node_pid",
                    "tool_results", "fixture_metadata", "interrupt_images", "fixture_rounds",
                    "session_tamper", "engine_stop_leaves_process", "engine_restart_same_pid",
                    # DS3-R3: one serial per HTTP request (never per round), a delayed
                    # follow-up request row, and a held send-effect for the early boundary.
                    "request_serial", "followup_pending", "followup_not_before_ms",
                    "followup_round_index", "followup_delay_ms", "hold_send_effect",
                    "hold_polls")

    def __init__(self, config, **opts):
        self.cfg = config
        self.opts = dict(opts)
        self.page = "chat"
        self.composer = ""
        self.cards = []          # list of raw desc strings
        self.assistant = []      # assistant body texts
        self.session_users = []  # prompt texts
        self.tool_calls = []     # (id, label, mode, roundIndex)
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
        self.include_images = opts.get("include_images", True)
        self.missing_final = opts.get("missing_final", False)
        self.never_finish = opts.get("never_finish", False)
        self.reuse_old_cards = opts.get("reuse_old_cards", False)
        self.error_b_final = opts.get("error_b_final", False)
        self.abort_zero_images = opts.get("abort_zero_images", False)
        self.session_path = opts.get("session_path", default_session_path(config["package"]))
        self.other_sessions = dict(opts.get("other_sessions") or {})
        self.apk_content = opts.get("apk_content", b"FAKE-APK-DEFAULT")
        self.chip_provider = opts.get("chip_provider")
        self.chip_wide = opts.get("chip_wide", False)
        self.no_sha256sum = opts.get("no_sha256sum", False)
        self.focus_variant = opts.get("focus_variant", "exact")
        self.concurrent_session_on_send = opts.get("concurrent_session_on_send")
        self.pending_layout = None
        self.pending_png = None
        self.probe_state = None
        self.local_probes = []
        # --- process/foreground simulation (device-shaped ps/proc replies) ---
        self.foreground_pkg = opts.get("foreground_pkg")
        self.app_pid = int(opts.get("app_pid", 4100))
        self.engine_pid = int(opts.get("engine_pid", 4401))
        self.last_engine_pid = self.engine_pid
        self.engine_start_ticks = int(opts.get("engine_start_ticks", 120000))
        self.engine_generation = int(opts.get("engine_generation", 1))
        self.ps_mode = opts.get("ps_mode", "ok")   # ok | fail | timeout | empty | decoy_only
        self.decoy_node_pid = int(opts.get("decoy_node_pid", 0))
        self.tool_results = bool(opts.get("tool_results", True))
        self.fixture_metadata = opts.get("fixture_metadata", "ok")  # ok | missing | wrong | stale
        self.interrupt_images = bool(opts.get("interrupt_images", False))
        self.fixture_rounds = []
        self.session_tamper = opts.get("session_tamper")  # None | drop_tool_result | ...
        self.engine_stop_leaves_process = bool(opts.get("engine_stop_leaves_process", False))
        self.engine_restart_same_pid = bool(opts.get("engine_restart_same_pid", False))
        # --- DS3-R3 request identity: the controlled server increments one serial per
        # HTTP request.  The tool request and its follow-up are therefore two different
        # requests with consecutive serials, and the follow-up row only appears after a
        # bounded delay (the tools have to execute first).
        self.request_serial = int(opts.get("request_serial", 0))
        self.followup_pending = False
        self.followup_not_before_ms = 0
        self.followup_round_index = None
        self.followup_delay_ms = int(opts.get("followup_delay_ms", 40))
        self.hold_send_effect = bool(opts.get("hold_send_effect", False))
        self.hold_polls = int(opts.get("hold_polls", 60))
        self.omit_followup_row = bool(opts.get("omit_followup_row", False))
        self.followup_serial_skip = bool(opts.get("followup_serial_skip", False))
        self.late_old_row = bool(opts.get("late_old_row", False))

    # ------------------------------------------------------------ state persistence
    def to_state(self) -> dict:
        state = {}
        for field in self.STATE_FIELDS:
            value = getattr(self, field)
            if field == "apk_content":
                value = base64.b64encode(value).decode("ascii")
            state[field] = value
        state["size"] = list(self.size)
        state["sends"] = [list(x) for x in self.sends]
        state["tool_calls"] = [list(x) for x in self.tool_calls]
        state["user_ts"] = list(self.user_ts)
        state["other_sessions"] = dict(self.other_sessions)
        state["fixture_rounds"] = list(self.fixture_rounds)
        return state

    def load_state(self, state: dict) -> None:
        for field in self.STATE_FIELDS:
            if field not in state:
                continue
            value = state[field]
            if field == "apk_content":
                value = base64.b64decode(value.encode("ascii"))
            setattr(self, field, value)
        self.size = tuple(state.get("size", self.size))
        self.sends = [tuple(x) for x in state.get("sends", [])]
        self.tool_calls = [tuple(x) for x in state.get("tool_calls", [])]
        self.user_ts = list(state.get("user_ts", []))
        self.other_sessions = dict(state.get("other_sessions") or {})
        self.fixture_rounds = list(state.get("fixture_rounds") or [])
        self.opts = dict(self.opts)

    # ------------------------------------------------------------ UI content
    def _card_desc(self, label, mode, terminal, output, image=True, index=0):
        out = output
        if image and self.include_images:
            out = out + (ABORT_IMAGE if mode == "abort" else IMAGE_NOTE)
        # Each round renders its own duration, exactly like real tool cards, so two
        # rounds never produce byte-identical card content (duplicates stay detectable).
        return ARCHIVED_CARD_STYLE.format(terminal="成功" if terminal == "success" else "失败",
                                          duration="%.1f" % (6.0 + 0.1 * index),
                                          label=label, mode=mode,
                                          output=out if out.endswith("\n") else out + "\n")[:-1]

    def _make_round_cards(self, mode, index=0):
        built = []
        if mode == "abort":
            for label in "ABC":
                desc = self._card_desc(label, "abort", "error", "partial-%s-3" % label,
                                       image=not self.abort_zero_images, index=index)
                built.append(desc)
        elif mode == "error":
            for label in "ABC":
                if label == "B":
                    output = "FINAL-B" if self.error_b_final else "partial-B-3"
                    built.append(self._card_desc(label, "error", "error", output,
                                                 image=False, index=index))
                else:
                    built.append(self._card_desc(label, "error", "success",
                                                 "FINAL-%s" % label, index=index))
        elif mode == "interrupt":
            # Archived real interrupt session: the stream is cut before tool results, so
            # the toolCall arguments are {} and the UI cannot be assumed to know
            # label/mode or to render an image.  Cards are terminal (error).
            for label in "ABC":
                desc = ('工具 c1_multi，执行失败，耗时 0.0s\n'
                        '入参: {}\npartial-%s-3' % label)
                if self.interrupt_images and self.include_images:
                    desc = desc + "\n" + IMAGE_NOTE + "\n" + ABORT_IMAGE
                built.append(desc)
        else:
            for label in "ABC":
                built.append(self._card_desc(label, mode, "success", "FINAL-%s" % label,
                                             index=index))
        return built

    def _visible_provider_label(self):
        if self.chip_provider:
            return str(self.chip_provider)
        if self.chip_wide:
            return "%s @u00b7 %s" % (self.provider, self.model)
        return str(self.provider)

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
        nodes.append(_node("android.widget.Button", desc="PiPoC", clickable=True,
                           bounds=_bounds(16, 300, 260, 380)))
        nodes.append(_node("android.widget.Button", desc=self._visible_provider_label(), clickable=True,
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
        if self.running and not self._held_send_effect():
            for label in "ABC":
                output = "partial-%s-3" % label
                desc = ("工具 c1_multi，运行中\nc1_multi\n运行中 · 6.0s\n"
                        '入参: {   "label": "%s",   "mode": "%s" }\n%s' % (label, self.running, output))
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
        return (datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc)
                .strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z")

    def _has_conversation(self):
        return bool(self.session_users)

    def _session_jsonl(self):
        rows = [{"type": "session", "version": 3, "id": DEFAULT_SESSION_ID,
                 "timestamp": "2026-11-05T04:46:59.161Z",
                 "cwd": "/data/data/%s/files" % self.cfg["package"]}]
        leaf = None
        model_change_id = "1feff5a2"
        rows.append({"type": "model_change", "id": model_change_id, "parentId": None,
                     "timestamp": "2026-11-05T04:46:59.614Z", "provider": self.provider,
                     "modelId": self.model})
        leaf = model_change_id
        thinking_id = "f06791f1"
        rows.append({"type": "thinking_level_change", "id": thinking_id, "parentId": leaf,
                     "timestamp": "2026-11-05T04:46:59.614Z", "thinkingLevel": "off"})
        leaf = thinking_id
        for i, prompt in enumerate(self.session_users):
            ts_ms = self.user_ts[i] if i < len(self.user_ts) else 0
            user_id = "u%d" % i
            rows.append({"type": "message", "id": user_id, "parentId": leaf,
                         "timestamp": self._ts_iso(ts_ms),
                         "message": {"role": "user", "timestamp": ts_ms,
                                     "content": [{"type": "text", "text": prompt}]}})
            leaf = user_id
            calls = [tc for tc in self.tool_calls if tc[3] == i]
            assistant_id = "a%d" % i
            content = [{"type": "text", "text": "C1 prefix " + calls[0][2]}] if calls else []
            calls_are_truncated = any(tc[2] == "interrupt" for tc in calls)
            content += [{"type": "toolCall", "id": tc[0], "name": "c1_multi",
                         "arguments": {} if calls_are_truncated
                         else {"label": tc[1], "mode": tc[2]}} for tc in calls]
            rows.append({"type": "message", "id": assistant_id, "parentId": leaf,
                         "timestamp": self._ts_iso(ts_ms + 200),
                         "message": {"role": "assistant", "timestamp": ts_ms + 200,
                                     "content": content}})
            leaf = assistant_id
            if self.tool_results and not calls_are_truncated:
                for tc in calls:
                    tid, label, mode = tc[0], tc[1], tc[2]
                    with_image = mode in ("success", "large", "interrupt-tools") or \
                        (mode == "error" and label in ("A", "C"))
                    if mode == "abort":
                        text = "C1 abort " + label
                    elif mode == "error" and label == "B":
                        text = "FINAL-B" if self.error_b_final else "C1 error B"
                    else:
                        text = "FINAL-" + label
                    parts = [{"type": "text", "text": text}]
                    if with_image:
                        parts.append({"type": "image",
                                      "data": base64.b64encode(
                                          b"\x89PNG\r\n\x1a\nFAKE-IMAGE").decode("ascii")})
                        parts.append({"type": "text", "text": IMAGE_NOTE})
                    result_id = "t%d%s" % (i, label)
                    rows.append({"type": "message", "id": result_id, "parentId": leaf,
                                 "timestamp": self._ts_iso(ts_ms + 300),
                                 "message": {"role": "toolResult", "toolCallId": tid,
                                             "toolName": "c1_multi", "content": parts}})
                    if self.session_tamper == "drop_tool_result" and label == "B":
                        rows.pop()
                        continue
                    leaf = result_id
            for mode, final in ASSISTANT_FINAL.items():
                if any(tc[2] == mode and tc[3] == i for tc in calls) and not self.missing_final:
                    final_id = "f%d%s" % (i, mode)
                    rows.append({"type": "message", "id": final_id, "parentId": leaf,
                                 "timestamp": self._ts_iso(ts_ms + 500),
                                 "message": {"role": "assistant", "timestamp": ts_ms + 500,
                                             "content": [{"type": "text", "text": final}]}})
                    leaf = final_id
        return ("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n").encode("utf8")

    def session_files(self) -> dict:
        files = {}
        if self._has_conversation():
            files[self.session_path] = self._session_jsonl()
        for path, raw in self.other_sessions.items():
            if isinstance(raw, bytes):
                files[path] = raw
            else:
                files[path] = str(raw).encode("utf8")
        return files

    # ------------------------------------------------------------ adb handling
    def _tap(self, x, y):
        self.tap_calls.append((x, y))
        if self.page == "engine":
            if self.engine_state == "running" and abs(y - 650) < 200 and x < 400:
                self.engine_state = "stopped"
                self.last_engine_pid = self.engine_pid
                if not self.engine_stop_leaves_process:
                    self.engine_pid = None      # the engine process is really gone
                self.engine_generation += 1
            elif self.engine_state == "stopped" and abs(y - 650) < 200 and x < 400:
                self.engine_state = "running"
                if self.engine_restart_same_pid:
                    self.engine_pid = self.last_engine_pid   # identity reuse defect
                else:
                    self.engine_pid = self.last_engine_pid + 137
                    self.engine_start_ticks += 1000  # new start identity
                self.last_engine_pid = self.engine_pid
                self.engine_generation += 1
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
        probe = re.fullmatch(r"/probe-state ([A-Za-z0-9_-]{16,96})", text)
        if probe:
            import time as _time
            rows = [json.loads(line) for line in self._session_jsonl().splitlines()]
            self.probe_state = {"schemaVersion": 1, "requestNonce": probe[1],
                "ok": self.engine_state == "running", "completedAtMs": int(_time.time() * 1000),
                "enginePid": 4401, "generationId": 1, "stopIntent": 0,
                "sessionFile": "/data/data/" + self.cfg["package"] + "/" + self.session_path,
                "sessionId": rows[0]["id"], "leafId": rows[-1].get("id"),
                "model": {"provider": self.provider, "id": self.model},
                "isStreaming": self.stop_visible, "isCompacting": False}
            self.local_probes.append({"nonce": probe[1], "modelRequestsBefore": len(self.sends)})
            self.composer = ""
            return
        m = re.search(r"C1R2 (interrupt-tools|interrupt|success|error|abort|large)", text)
        if not m:
            return
        mode = m.group(1)
        import time as _time
        sent_ms = int(_time.time() * 1000)
        self.sends.append((mode, text))
        # One serial per HTTP request, exactly like the controlled server: the tool
        # request and its follow-up are two different requests.
        self.request_serial += 1
        first_serial = self.request_serial
        # Stage semantics of the controlled truncation:
        #   interrupt       -> the first response is cut before tools complete (early)
        #   interrupt-tools -> the tool request completes, the follow-up answer is cut
        truncated_first = mode == "interrupt"
        self._append_fixture_row(mode, sent_ms, followup=False,
                                 truncated=truncated_first, serial=first_serial,
                                 tool_ids=[], message_count=2)
        if self.late_old_row:
            # fault injection: an old round's row is appended late, right where this
            # round's follow-up should be - serial/time/append-order must reject it.
            self._append_fixture_row(mode, sent_ms - 60000, followup=True,
                                     truncated=True, serial=max(1, first_serial - 1),
                                     tool_ids=["stale-ID"], message_count=4)
        index = len(self.session_users)
        self.user_ts.append(sent_ms)
        self.session_users.append(text)
        for label in "ABC":
            self.tool_calls.append(("c1-r2-%d-%s" % (index + 1, label), label, mode, index))
        # A held send effect neither clears the composer nor shows a stop marker until
        # hold_polls observations have passed, so the send gate cannot confirm the
        # effect inside its own window.  The process then stops AFTER sends.json was
        # written but BEFORE the round record/phase commit (early cross-process
        # boundary), with the UI left idle so a resumed process can re-verify it.
        self.composer = ""
        self.stop_visible = False if self.hold_send_effect else True
        self.running = mode
        self.polls_since_send = 0
        self.scrolled_away = False
        if self.concurrent_session_on_send:
            path, raw = self.concurrent_session_on_send
            self.other_sessions[path] = raw

    def _append_fixture_row(self, mode, sent_ms, followup, truncated, serial=None,
                            tool_ids=None, message_count=None):
        """Append one derived-metadata row (never request/response bodies).

        DS3-R3: the row carries the per-request serial (the controlled server increments
        it for every HTTP request), the returned tool ids of the follow-up request and the
        request's message count; the follow-up is a separate request row.
        """
        if not self.cfg.get("fixtureRequestLog") or self.opts.get("suppress_fixture_log"):
            return None
        row = {"at": sent_ms, "mode": mode,
               "serial": int(serial if serial is not None else 0),
               "followup": bool(followup),
               "messageCount": message_count if message_count is not None else (
                   4 if followup else 2)}
        if tool_ids is not None:
            row["toolIds"] = list(tool_ids)
        if self.fixture_metadata == "ok":
            row.update({
                "deliberateDisconnect": bool(truncated),
                "responseEndsDone": not truncated,
                "responseBytes": len(mode) * 997 + (311 if not followup else 197),
                "responseSha256": _sha(("fixture-response:%s:%s" % (mode, followup)).encode("utf8")),
                "responseTruncated": bool(truncated),
                "engineGeneration": self.engine_generation,
                "enginePid": self.engine_pid,
            })
        elif self.fixture_metadata == "stale":
            row.update({"at": sent_ms - 600000, "deliberateDisconnect": bool(truncated),
                        "responseEndsDone": not truncated, "responseBytes": 12345,
                        "responseSha256": _sha(b"stale")})
        elif self.fixture_metadata == "wrong":
            row.update({"deliberateDisconnect": not truncated,
                        "responseEndsDone": True, "responseBytes": 0,
                        "responseSha256": "not-a-sha256"})
        elif self.fixture_metadata == "missing":
            pass
        self.fixture_rounds.append(row)
        with open(self.cfg["fixtureRequestLog"], "a", encoding="utf8", newline="\n") as f:
            f.write(json.dumps(row) + "\n")
        return row

    def _settle_abort(self):
        if self.running != "abort":
            return
        self.cards.extend(self._make_round_cards("abort", len(self.session_users) - 1))
        self.stop_visible = False
        self.running = None

    def _held_send_effect(self):
        """True while the send-effect fault injection hides the running/terminal state."""
        return (self.hold_send_effect and self.running is not None
                and self.polls_since_send <= self.hold_polls)

    def _advance_followup(self):
        """Append the follow-up request row only after the bounded tool delay."""
        if not self.followup_pending:
            return
        import time as _time
        now_ms = int(_time.time() * 1000)
        if now_ms < self.followup_not_before_ms:
            return
        self.followup_pending = False
        self.request_serial += 1
        if self.followup_serial_skip:
            self.request_serial += 1     # fault injection: not the next request
        index = self.followup_round_index
        ids = [tc[0] for tc in self.tool_calls if tc[3] == index]
        self._append_fixture_row("interrupt-tools", now_ms, followup=True, truncated=True,
                                 serial=self.request_serial, tool_ids=ids,
                                 message_count=4)

    def _advance(self):
        self._advance_followup()
        if not self.running:
            return
        self.polls_since_send += 1
        if self.never_finish:
            return
        if self.hold_send_effect and self.polls_since_send <= self.hold_polls:
            # fault injection: the send effect is invisible for this many observations
            return
        if self.polls_since_send < self.terminal_after_polls:
            return
        mode = self.running
        if mode == "abort":
            return
        new = self._make_round_cards(mode, len(self.session_users) - 1)
        if self.reuse_old_cards:
            new = list(self.cards[:3])
        self.cards.extend(new)
        if mode != "abort" and mode in ASSISTANT_FINAL and not self.missing_final:
            self.assistant.append(ASSISTANT_FINAL[mode])
        if mode == "interrupt-tools" and not self.omit_followup_row:
            # the tools have now produced their results; the app sends the follow-up
            # request only after a bounded delay (it is a second HTTP request).
            import time as _time
            self.followup_pending = True
            self.followup_round_index = len(self.session_users) - 1
            self.followup_not_before_ms = (int(_time.time() * 1000)
                                           + self.followup_delay_ms)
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
            content = self.apk_content
            def side(path=local):
                with open(path, "wb") as f:
                    f.write(content)
            return {"exit": 0, "side_effect": side}
        if cmd == "exec-out":
            return self._exec_out(tail[1:])
        return {"exit": 1, "stderr": ("unknown adb tail " + str(tail)).encode()}

    def _focus_line(self, package, activity="com.pipocket.pipocket.MainActivity"):
        return "mCurrentFocus=Window{1 u0 %s/%s}" % (package, activity)

    # ------------------------------------------------------------ process simulation
    def _pid_row(self, pid):
        pid = int(pid)
        if pid == self.app_pid:
            return {"pid": pid, "ppid": 1, "name": self.cfg["package"],
                    "argv": [self.cfg["package"]], "start": 100000}
        if self.engine_pid and pid == int(self.engine_pid):
            pkg = self.cfg["package"]
            return {"pid": pid, "ppid": self.app_pid, "name": "libnode.so",
                    "argv": ["/data/app/%s-1/lib/arm64/libnode.so" % pkg,
                             "/data/data/%s/files/engine/pi.js" % pkg],
                    "start": self.engine_start_ticks}
        if self.decoy_node_pid and pid == self.decoy_node_pid:
            return {"pid": pid, "ppid": 1, "name": "node",
                    "argv": ["/system/bin/node", "--worker"], "start": 77777}
        return None

    def _proc_stat(self, pid, row):
        # field 22 is starttime; the parser splits after the last ')'.
        return "%d (%s) S %d %s 20 0 8 0 %d 0 0" % (
            row["pid"], row["name"], row["ppid"], "0 " * 13, row["start"])

    def _ps_output(self, with_o):
        rows = []
        for pid in (self.app_pid, self.engine_pid, self.decoy_node_pid or None):
            if pid is None:
                continue
            row = self._pid_row(pid)
            if row is not None:
                rows.append(row)
        if with_o:
            lines = ["PID PPID NAME ARGS"]
            for row in rows:
                lines.append("%d %d %s %s" % (row["pid"], row["ppid"], row["name"],
                                              " ".join(row["argv"])))
        else:
            lines = ["USER PID PPID VSZ RSS WCHAN ADDR S NAME"]
            for row in rows:
                lines.append("u0_a123 %d %d 123456 23456 0 0 S %s"
                             % (row["pid"], row["ppid"], row["name"]))
        return ("\n".join(lines) + "\n").encode()

    def _shell(self, args):
        if args[:2] == ["dumpsys", "window"]:
            pkg = self.foreground_pkg or self.cfg["package"]
            variant = self.focus_variant if (self.foreground_pkg or "exact_fg") == "exact_fg" \
                else self.focus_variant
            if variant == "exact":
                lines = [self._focus_line(pkg)]
            elif variant == "prefix-other":
                lines = [self._focus_line(pkg + ".helper")]
            elif variant == "suffix-other":
                lines = [self._focus_line(pkg + "2")]
            elif variant == "lockscreen":
                lines = [self._focus_line("com.android.systemui",
                                          "com.android.systemui.statusbar.phone.KeyguardStatusBarView")]
            elif variant == "null":
                lines = ["mCurrentFocus=null"]
            elif variant == "unparsable":
                lines = ["mCurrentFocus=Window{abc}"]
            elif variant == "multiple":
                lines = [self._focus_line(pkg), self._focus_line("com.android.systemui")] 
            else:
                raise AssertionError("unknown focus_variant %r" % variant)
            return {"exit": 0, "stdout": ("\n".join(lines) + "\n").encode()}
        if args[:2] == ["dumpsys", "input_method"] or args[:3] == ["dumpsys", "input", "method"]:
            return {"exit": 0, "stdout": b"mInputShown=%s\n" % (b"true" if self.composer else b"false")}
        if args[:2] == ["dumpsys", "meminfo"]:
            return {"exit": 0, "stdout": b"TOTAL PSS:   123456\n"}
        if args[:2] == ["pm", "path"]:
            return {"exit": 0, "stdout": ("package:/data/app/%s/base.apk\n" % self.cfg["package"]).encode()}
        if args[:1] == ["am"] and "force-stop" in args:
            return {"exit": 0}
        if args[:1] == ["am"] and "start" in args:
            self.page = "chat"
            self.composer = ""
            self.foreground_pkg = None       # the app comes back to the foreground
            return {"exit": 0}
        if args[:1] == ["settings"]:
            return {"exit": 0, "stdout": b"com.iflytek.inputmethod/.FlyIME\n"}
        if args[:1] == ["ps"]:
            # Simulated process table.  DS3-R1 process identity gates must be able to
            # tell the app's own engine child from a decoy or an unknown ps result.
            if self.ps_mode == "fail":
                return {"exit": 1, "stderr": b"ps: permission denied"}
            if self.ps_mode == "timeout":
                return {"exit": 124, "stderr": b"ps timed out"}
            if self.ps_mode == "empty":
                return {"exit": 0, "stdout": b""}
            return {"exit": 0, "stdout": self._ps_output("-o" in args)}
        if args[:1] == ["cat"] and len(args) >= 2:
            path = args[1]
            if path.startswith("/proc/") and path.endswith("/stat"):
                pid = path.split("/")[2]
                row = self._pid_row(pid)
                if row is None:
                    return {"exit": 1, "stderr": b"no such process"}
                return {"exit": 0, "stdout": (self._proc_stat(pid, row) + "\n").encode()}
            if path.startswith("/proc/") and path.endswith("/cmdline"):
                pid = path.split("/")[2]
                row = self._pid_row(pid)
                if row is None:
                    return {"exit": 1, "stderr": b"no such process"}
                return {"exit": 0, "stdout": ("\x00".join(row["argv"]) + "\x00").encode()}
            return {"exit": 1, "stderr": b"no such file"}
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
                elif code in ("3", "KEYCODE_HOME"):
                    self.foreground_pkg = self.opts.get("home_package", "com.android.launcher3")
                return {"exit": 0}
            if op == "swipe":
                if not self.stop_visible:
                    self.scrolled_away = True
                return {"exit": 0}
            return {"exit": 1}
        return {"exit": 1, "stderr": ("unknown shell args " + str(args)).encode()}

    def _exec_out(self, args):
        if args[:2] == ["screencap", "-p"]:
            w, h = self.size
            header = (b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR"
                      + struct.pack(">II", w, h) + b"\x08\x06\x00\x00\x00" + b"\x00" * 16)
            return {"exit": 0, "stdout": header}
        if len(args) >= 2 and args[0] == "run-as" and args[1] == self.cfg["package"]:
            rest = args[2:]
            if rest and rest[0] == "sh" and len(rest) >= 3 and rest[1] == "-c":
                command = rest[2]
                files = self.session_files()
                if command.startswith("if test -e "):
                    path = command.split()[3].rstrip(";")
                    return {"exit": 0, "stdout": files[path]} if path in files else {"exit": 44}
                if "sha256sum" in command and not self.no_sha256sum:
                    lines = sorted("%s  %s" % (_sha(raw), path) for path, raw in files.items())
                    return {"exit": 0, "stdout": ("\n".join(lines) + ("\n" if lines else "")).encode()}
                if "find " in command or command.strip().startswith("ls"):
                    lines = sorted(files)
                    return {"exit": 0, "stdout": ("\n".join(lines) + ("\n" if lines else "")).encode()}
                if command.strip().startswith("cat "):
                    path = command.strip()[4:].strip()
                    if path in files:
                        return {"exit": 0, "stdout": files[path]}
                    return {"exit": 1, "stderr": b"no such session file"}
                return {"exit": 1, "stderr": ("unknown run-as shell command " + command).encode()}
            if rest and rest[0] == "cat" and len(rest) >= 2:
                path = rest[1]
                if path == "files/ds6-current-state.json":
                    return {"exit": 0, "stdout": json.dumps(self.probe_state).encode()} if self.probe_state else {"exit": 1}
                files = self.session_files()
                if path in files:
                    return {"exit": 0, "stdout": files[path]}
                return {"exit": 1, "stderr": b"no such session file"}
            if rest and rest[0] in ("find", "ls"):
                files = self.session_files()
                lines = sorted(files)
                return {"exit": 0, "stdout": ("\n".join(lines) + ("\n" if lines else "")).encode()}
            return {"exit": 1, "stderr": ("unknown run-as args " + str(rest)).encode()}
        return {"exit": 1, "stderr": ("unknown exec-out " + str(args)).encode()}