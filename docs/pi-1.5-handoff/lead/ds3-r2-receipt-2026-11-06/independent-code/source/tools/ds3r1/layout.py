"""Parse AndroidCLI layout JSON (archived real shape) into accept/reject facts.

Node source shape (archived): window dicts have bounds/content/layer/type/window-title;
content nodes have class/text/content-desc/bounds/interactions/state.  Selection
derives from those fields only, following the archived real UI:
  - assistant message bodies are android.view.View nodes with non-empty text
  - tool cards are android.view.View nodes whose content-desc starts "工具 c1_multi"
  - buttons are android.widget.Button; nav entries are clickable android.view.View
The archived shapes are pinned in checks/ARCHIVED-UI-SHAPES.json and tested in
checks/NEGATIVES.json; no script may pass with a shape that does not match them.
"""
from __future__ import annotations

import hashlib
import json
import re

CHAT_NAV = "聊天"
SESSIONS_NAV = "会话"
ENGINE_NAV = "引擎"
SETTINGS_NAV = "设置"
SEND_BUTTON = "发送"
STOP_BUTTON = "停止生成"
BACK_TO_BOTTOM_PREFIX = "回到底部"
CARD_PREFIX = "工具 c1_multi"
RUNNING_CARD_PREFIX = "工具 c1_multi，运行中"
ENGINE_STOP = "停止引擎"
ENGINE_START = "启动引擎"
ENGINE_RUNNING_TEXT = "引擎运行中"
ENGINE_STOPPED_TEXT = "引擎已停止"
ENGINE_READY_TEXT = "引擎已就绪"
ABORTED_NOTICE_PREFIX = "已中止"
NAV_LABELS = (CHAT_NAV, SESSIONS_NAV, ENGINE_NAV, SETTINGS_NAV)

CARD_RE = re.compile(r"^工具 c1_multi，执行(成功|失败)，耗时 ([0-9.]+)s\n入参: (\{.*?\})\n?(.*)$", re.S)
CARD_START_RE = re.compile(r"^工具 c1_multi，执行(成功|失败)，耗时 ([0-9.]+)s")
LABEL_RE = re.compile(r'"label"\s*:\s*"([A-Za-z0-9_-]+)"')
MODE_RE = re.compile(r'"mode"\s*:\s*"([A-Za-z0-9_-]+)"')
FINAL_RE = re.compile(r"FINAL-([A-Z])")
PARTIAL_RE = re.compile(r"partial-([A-Z])-(\d+)")
IMAGE_MARKERS = ("[Image: original ", "图片 · image/")
# Archived real card rendering (C3-R3 phone dumps): the model image text marker and the
# UI image meta line.  They are removed before comparing card text with the session
# toolResult text, so the comparison is exact on the model-authored text only.
IMAGE_MARKER_RE = re.compile(
    r"\[Image: original \d+x\d+, displayed at \d+x\d+\. "
    r"Multiply coordinates by [0-9.]+ to map to original image\.\]")
IMAGE_META_RE = re.compile(r"图片 · image/png · 约 [0-9.]+ KB（点图放大）")


class LayoutInvalid(RuntimeError):
    pass


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _interactions(node) -> list:
    inter = node.get("interactions")
    return inter if isinstance(inter, list) else []


def is_clickable(node) -> bool:
    return "CLICKABLE" in _interactions(node)


def is_focusable(node) -> bool:
    return "FOCUSABLE" in _interactions(node)


def node_class(node) -> str:
    return str(node.get("class") or "")


def node_desc(node) -> str:
    return str(node.get("content-desc") or "")


def node_text(node) -> str:
    return str(node.get("text") or "")


def node_sha(node) -> str:
    payload = json.dumps(node, ensure_ascii=False, sort_keys=True)
    return sha256_hex(payload.encode("utf8"))


def parse_bounds(bounds: str):
    m = re.findall(r"-?\d+", str(bounds or ""))
    if len(m) != 4:
        return None
    return tuple(int(x) for x in m)


def parse_layout_payload(raw: bytes):
    """Validate the archived layout envelope; return application nodes."""
    try:
        data = json.loads(raw.decode("utf8"))
    except Exception as exc:  # noqa: BLE001 - reported as collection failure
        raise LayoutInvalid("layout JSON unreadable: %s" % exc)
    if not isinstance(data, list):
        raise LayoutInvalid("layout payload is not a window list")
    apps = [w for w in data if isinstance(w, dict) and w.get("type") == "APPLICATION"]
    if not apps:
        raise LayoutInvalid("layout has no APPLICATION window")
    nodes = [n for w in apps for n in w.get("content", []) if isinstance(n, dict)]
    if len(nodes) < 8:
        raise LayoutInvalid("application window has too few nodes (%d)" % len(nodes))
    return nodes, data


def ui_anchors(nodes) -> dict:
    """Facts that prove this is the app UI, not an arbitrary window."""
    descs = [node_desc(n) for n in nodes]
    classes = [node_class(n) for n in nodes]
    return {
        "hasComposer": "android.widget.EditText" in classes,
        "hasSend": any(d == SEND_BUTTON for d in descs),
        "navs": [d for d in NAV_LABELS if d in descs],
    }


def anchor_ok(nodes) -> bool:
    a = ui_anchors(nodes)
    return a["hasComposer"] or a["hasSend"] or len(a["navs"]) >= 2


class Card:
    __slots__ = ("label", "mode", "terminal", "duration_s", "output_text", "raw_desc", "sha")

    def __init__(self, label, mode, terminal, duration_s, output_text, raw_desc):
        self.label = label
        self.mode = mode
        self.terminal = terminal  # "success" | "error" | None
        self.duration_s = duration_s
        self.output_text = output_text
        self.raw_desc = raw_desc
        self.sha = sha256_hex(raw_desc.encode("utf8"))

    @property
    def has_image(self):
        return any(m in self.output_text for m in IMAGE_MARKERS)

    @property
    def finals(self):
        return FINAL_RE.findall(self.output_text)

    @property
    def partials(self):
        return PARTIAL_RE.findall(self.output_text)

    @property
    def visible_text(self) -> str:
        """Model-authored card text with image rendering markers removed."""
        text = IMAGE_MARKER_RE.sub("", self.output_text)
        text = IMAGE_META_RE.sub("", text)
        return text.strip()

    @property
    def image_marker_count(self) -> int:
        return len(IMAGE_MARKER_RE.findall(self.output_text)) + \
            len(IMAGE_META_RE.findall(self.output_text))

    def to_dict(self):
        return {"label": self.label, "mode": self.mode, "terminal": self.terminal,
                "durationSeconds": self.duration_s, "hasImage": self.has_image,
                "finals": self.finals, "partials": self.partials,
                "outputSha256": sha256_hex(self.output_text.encode("utf8")),
                "descSha256": self.sha}


def parse_running_card(desc: str):
    if not desc.startswith(RUNNING_CARD_PREFIX):
        return None
    label_m = LABEL_RE.search(desc)
    mode_m = MODE_RE.search(desc)
    label = label_m.group(1) if label_m else None
    mode = mode_m.group(1) if mode_m else None
    idx = desc.find("入参:")
    tail = desc[idx:] if idx >= 0 else ""
    nl = tail.find("\n")
    output = tail[nl + 1:] if nl >= 0 else ""
    return Card(label, mode, None, None, output, desc)


def parse_card(desc: str):
    if not desc.startswith(CARD_PREFIX):
        return None
    head = CARD_START_RE.match(desc)
    if not head:
        return None
    terminal = "success" if head.group(1) == "成功" else "error"
    duration = float(head.group(2))
    label_m = LABEL_RE.search(desc)
    mode_m = MODE_RE.search(desc)
    label = label_m.group(1) if label_m else None
    mode = mode_m.group(1) if mode_m else None
    idx = desc.find("入参:")
    tail = desc[idx:] if idx >= 0 else ""
    nl = tail.find("\n")
    output = tail[nl + 1:] if nl >= 0 else ""
    return Card(label, mode, terminal, duration, output, desc)


class Snapshot:
    def __init__(self, prepare_id, nonce, nodes, payload_sha, raw_bytes_len):
        self.prepare_id = prepare_id
        self.nonce = nonce
        self.payload_sha = payload_sha
        self.raw_bytes_len = raw_bytes_len
        self.nodes = nodes
        self.assistant_texts = [node_text(n) for n in nodes
                                if node_text(n) and node_class(n) == "android.view.View"]
        self.all_texts = [node_text(n) for n in nodes if node_text(n)]
        self.message_descs = [node_desc(n) for n in nodes
                              if node_desc(n) and node_class(n) == "android.view.View"
                              and not is_clickable(n) and not node_desc(n).startswith(CARD_PREFIX)
                              and not node_desc(n).startswith(ABORTED_NOTICE_PREFIX)
                              and node_desc(n) not in NAV_LABELS]
        parsed = []
        for n in nodes:
            desc = node_desc(n)
            if not desc.startswith(CARD_PREFIX):
                continue
            card = parse_card(desc) or parse_running_card(desc)
            if card is not None:
                parsed.append(card)
        self.cards = parsed
        self.buttons = {node_desc(n): n for n in nodes
                        if node_class(n) == "android.widget.Button" and node_desc(n)}
        self.clickable_views = {node_desc(n): n for n in nodes
                                if node_class(n) == "android.view.View" and is_clickable(n) and node_desc(n)}
        self.composer = next((n for n in nodes if node_class(n) == "android.widget.EditText"), None)
        self.anchors = ui_anchors(nodes)

    # ---- derived facts ----
    @property
    def composer_text(self) -> str:
        return node_text(self.composer) if self.composer is not None else ""

    @property
    def stop_visible(self) -> bool:
        return STOP_BUTTON in self.buttons or STOP_BUTTON in self.clickable_views

    @property
    def send_clickable(self) -> bool:
        node = self.buttons.get(SEND_BUTTON)
        return bool(node is not None and is_clickable(node))

    @property
    def provider_buttons(self) -> list:
        return [d for d in self.buttons if d.startswith("probe-")]

    @property
    def chat_nav_present(self) -> bool:
        return CHAT_NAV in self.clickable_views

    @property
    def back_to_bottom_visible(self) -> bool:
        return any(d.startswith(BACK_TO_BOTTOM_PREFIX) for d in self.clickable_views)

    @property
    def aborted_notice(self) -> list:
        return [node_desc(n) for n in self.nodes if node_desc(n).startswith(ABORTED_NOTICE_PREFIX)]

    def card_hashes(self) -> set:
        return {c.sha for c in self.cards}

    def page(self) -> str:
        if ENGINE_STOP in self.clickable_views or ENGINE_START in self.clickable_views \
                or any(ENGINE_RUNNING_TEXT in d or ENGINE_STOPPED_TEXT in d for d in self.all_texts + list(self.message_descs)):
            return "engine"
        if SEND_BUTTON in self.buttons or self.cards or self.composer is not None:
            return "chat"
        if SESSIONS_NAV in self.clickable_views:
            return "other"
        return "unknown"

    def find_assistant_final(self, expected: str) -> list:
        pools = list(self.assistant_texts) + list(self.message_descs)
        return [t for t in pools if expected in t]

    def offscreen_nodes(self, width, height):
        out = []
        for n in self.nodes:
            b = parse_bounds(n.get("bounds"))
            if b is None:
                continue
            x1, y1, x2, y2 = b
            if x2 <= 0 or y2 <= 0 or x1 >= width or y1 >= height:
                out.append(n)
        return out

    def to_dict(self):
        return {"prepareId": self.prepare_id, "nonce": self.nonce, "payloadSha256": self.payload_sha,
                "rawBytes": self.raw_bytes_len, "page": self.page(),
                "nodeCount": len(self.nodes), "cards": [c.to_dict() for c in self.cards],
                "assistantTexts": self.assistant_texts[:20],
                "messageDescs": self.message_descs[:20],
                "buttons": sorted(self.buttons), "clickableViews": sorted(self.clickable_views),
                "composerText": self.composer_text, "stopVisible": self.stop_visible,
                "sendClickable": self.send_clickable, "providerButtons": self.provider_buttons,
                "backToBottomVisible": self.back_to_bottom_visible,
                "abortedNotice": self.aborted_notice, "anchors": self.anchors}

FOCUS_LINE_PREFIX = "mCurrentFocus="
# Real Android format: "mCurrentFocus=Window{9d5f8d3 u0 com.pkg/com.pkg.MainActivity}"
# The component package is matched as a whole token, so a package that merely has
# the target as prefix/suffix (com.pkg.helper, com.pkg2) does not pass.
FOCUS_COMPONENT_RE = re.compile(
    r"^mCurrentFocus=Window\{[^}]*?\s([A-Za-z0-9_.]+)/([A-Za-z0-9_.$]+)\}\s*$")


def parse_current_focus(text) -> list:
    """Parse every mCurrentFocus line into exact (package, activity) components.

    Returns [] when the window manager reports no focus (for example
    mCurrentFocus=null).  Raises LayoutInvalid for a malformed line: a focus
    value that cannot be split at the component boundary must never be compared
    by substring.
    """
    items = []
    for line in str(text or "").splitlines():
        line = line.strip()
        if not line.startswith(FOCUS_LINE_PREFIX):
            continue
        value = line[len(FOCUS_LINE_PREFIX):].strip()
        if value in ("", "null", "null}"):
            continue
        match = FOCUS_COMPONENT_RE.match(line)
        if not match:
            raise LayoutInvalid("mCurrentFocus line is not a parseable component: %r" % line)
        items.append({"package": match.group(1), "activity": match.group(2), "raw": line})
    return items


def provider_label_forms(provider: str, model: str) -> list:
    """Exact model-chip labels the App renders (narrow = provider, wide = provider middle-dot model)."""
    forms = [str(provider), "%s \u00b7 %s" % (provider, model)]
    out = []
    for form in forms:
        if form and form not in out:
            out.append(form)
    return out
