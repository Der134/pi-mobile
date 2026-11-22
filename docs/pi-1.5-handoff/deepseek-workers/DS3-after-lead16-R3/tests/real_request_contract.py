"""DS3-R3 real request-contract evidence.

Starts the ACTUAL controlled Node faux server on loopback, performs the tool request and
the follow-up as two real HTTP requests, records what the client received, then feeds the
server's derived metadata into the REAL verifier of two trees:

  * the sealed R2 post-image tree (must WRONGLY reject the true sample, and wrong-accept
    the old same-serial shape - the reported defect), and
  * this R3 tree (must PASS the true sample and reject every misplaced variant).

The CLI path consumes the same request contract end-to-end in run_cli_suite_r2.py
(case-c-tools K3/K6); this file proves the verifier contract against a real socket.
No device, no model, no body content is persisted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMAGE_NOTE = ("[Image: original 4096x2048, displayed at 2000x1000. "
              "Multiply coordinates by 2.05 to map to original image.]")
MODES = "interrupt-tools"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def post(port: int, messages: list) -> dict:
    body = json.dumps({"model": "c1-r2", "messages": messages}).encode("utf-8")
    request = urllib.request.Request(
        "http://127.0.0.1:%d/v1/chat/completions" % port, data=body,
        headers={"content-type": "application/json"})
    started = time.time()
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            raw = response.read()
            status = response.status
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        status = exc.code
    return {"status": status, "bytes": len(raw), "sha256": sha256(raw),
            "endedWithDone": b"data: [DONE]" in raw,
            "text": raw.decode("utf-8", "replace"),
            "atUnix": started}


def parse_tool_calls(sse_text: str) -> list:
    """Recover the toolCall ids/arguments the client actually received in the SSE."""
    calls = {}
    for line in sse_text.splitlines():
        if not line.startswith("data: "):
            continue
        payload = line[len("data: "):].strip()
        if payload == "[DONE]":
            continue
        try:
            chunk = json.loads(payload)
        except json.JSONDecodeError:
            continue
        for choice in chunk.get("choices") or []:
            delta = choice.get("delta") or {}
            for part in delta.get("tool_calls") or []:
                index = int(part.get("index", 0))
                entry = calls.setdefault(index, {"id": None, "name": None, "arguments": ""})
                if part.get("id"):
                    entry["id"] = part["id"]
                function = part.get("function") or {}
                if function.get("name"):
                    entry["name"] = function["name"]
                if function.get("arguments"):
                    entry["arguments"] += function["arguments"]
    out = []
    for index in sorted(calls):
        entry = calls[index]
        try:
            arguments = json.loads(entry["arguments"] or "{}")
        except json.JSONDecodeError:
            arguments = {}
        out.append({"index": index, "id": entry["id"], "name": entry["name"],
                    "arguments": arguments})
    return out


def read_rows(log_dir: Path) -> list:
    path = log_dir / "requests.jsonl"
    for _ in range(50):
        if path.exists() and path.stat().st_size:
            break
        time.sleep(0.05)
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def start_server(work_tree: Path, log_dir: Path) -> tuple:
    port = free_port()
    argv = ["node", str(work_tree / "fixtures" / "faux-server-r2.mjs")]
    env = dict(os.environ)
    env["C1_R2_PORT"] = str(port)
    env["C1_R2_LOG"] = str(log_dir)
    proc = subprocess.Popen(argv, cwd=str(ROOT), env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, encoding="utf-8")
    deadline = time.time() + 15
    while time.time() < deadline:
        if proc.poll() is not None:
            raise SystemExit("fixture server exited early: %s" % (proc.stderr.read()[:500],))
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.25):
                return proc, port, argv
        except OSError:
            time.sleep(0.05)
    proc.terminate()
    raise SystemExit("fixture server did not listen on 127.0.0.1:%d" % port)


def build_sample(rows: list, tool_calls: list, tool_row: dict, follow_row: dict,
                 warm_rows: list) -> dict:
    """Everything the verifier needs, with metadata taken from the real rows."""
    ids = [call["id"] for call in tool_calls]
    labels = [call["arguments"].get("label") for call in tool_calls]
    round_id = "case-c-tools-interrupt-tools-r01"
    cards = [{"label": label, "mode": MODES, "terminal": "success",
              "output": "FINAL-%s %s" % (label, IMAGE_NOTE)} for label in labels]
    binding = {
        "toolCalls": [{"id": call["id"], "name": call["name"] or "c1_multi",
                       "arguments": call["arguments"]} for call in tool_calls],
        "toolResults": [{"toolCallId": call["id"], "toolName": "c1_multi",
                         "texts": ["FINAL-%s" % call["arguments"].get("label"), IMAGE_NOTE],
                         "imageCount": 1} for call in tool_calls],
        "roundId": round_id,
    }
    metadata = {
        "toolRequest": {"serial": tool_row.get("serial"),
                        "fixtureIndex": rows.index(tool_row),
                        "at": tool_row.get("at"), "mode": tool_row.get("mode"),
                        "followup": tool_row.get("followup"),
                        "responseEndsDone": tool_row.get("responseEndsDone"),
                        "deliberateDisconnect": tool_row.get("deliberateDisconnect")},
        "followup": {"serial": follow_row.get("serial"),
                     "fixtureIndex": rows.index(follow_row),
                     "at": follow_row.get("at"), "mode": follow_row.get("mode"),
                     "followup": follow_row.get("followup"),
                     "toolIds": follow_row.get("toolIds"),
                     "deliberateDisconnect": follow_row.get("deliberateDisconnect"),
                     "responseEndsDone": follow_row.get("responseEndsDone"),
                     "responseBytes": follow_row.get("responseBytes"),
                     "responseSha256": follow_row.get("responseSha256")},
    }
    round_info = {"roundId": round_id, "caseId": "REAL-" + round_id,
                  "sentAtMs": int(tool_row.get("at") or 0) - 500,
                  "fixtureRequest": {"serial": tool_row.get("serial"),
                                     "index": rows.index(tool_row)}}
    stable = {"consecutive": 3, "cardHashes": sorted("real-card-" + str(label)
                                                     for label in labels)}
    return {"cards": cards, "binding": binding, "metadata": metadata,
            "round_info": round_info, "stable": stable,
            "warmup": {"rows": len(warm_rows), "serials": [r.get("serial") for r in warm_rows]},
            "toolCallIds": ids}


def worker(tree: Path, samples_path: Path, out_path: Path) -> int:
    sys.path.insert(0, str(tree / "tools"))
    from ds3r1 import layout as L                     # noqa: E402
    from ds3r1 import expectations as E               # noqa: E402
    from types import SimpleNamespace as S            # noqa: E402

    samples = json.loads(samples_path.read_text(encoding="utf-8"))

    def make_snap(cards):
        built = [L.Card(card["label"], card["mode"], card["terminal"], 1.0,
                        card["output"], "real-" + card["label"] + "-" + str(index))
                 for index, card in enumerate(cards)]
        return S(cards=built, stop_visible=False, page=lambda: "chat",
                 find_assistant_final=lambda text: [],
                 card_hashes=lambda: {c.sha for c in built},
                 to_dict=lambda: {"cards": [c.to_dict() for c in built]})

    def run(sample_metadata, sample_round_info, cards=None):
        snap = make_snap(cards if cards is not None else samples["cards"])
        stable = dict(samples["stable"])
        stable["cardHashes"] = sorted(snap.card_hashes())
        try:
            verdict = E.verify_tool_started_truncation(
                snap, [], samples["binding"], sample_metadata, stable,
                round_info=sample_round_info)
            return {"ok": verdict.ok, "status": verdict.status,
                    "reasons": verdict.reasons[:8],
                    "failedChecks": [c["name"] for c in verdict.checks if not c["ok"]][:8]}
        except Exception as exc:  # noqa: BLE001 - an exception is not a target verdict
            return {"ok": False, "status": "EXCEPTION", "reasons": [repr(exc)[:200]],
                    "failedChecks": []}

    meta = samples["metadata"]
    round_info = samples["round_info"]
    results = {}
    results["true-sample"] = run(meta, round_info)
    same_serial = json.loads(json.dumps(meta))
    same_serial["followup"]["serial"] = same_serial["toolRequest"]["serial"]
    same_serial["followup"]["at"] = same_serial["toolRequest"]["at"]
    results["old-same-serial-shape"] = run(same_serial, round_info)
    wrong_round = json.loads(json.dumps(meta))
    wrong_round_round_info = json.loads(json.dumps(round_info))
    warm = samples["warmup"]
    wrong_round_round_info["fixtureRequest"] = {
        "serial": warm["serials"][0] if warm["serials"] else 1, "index": 0}
    results["wrong-round"] = run(wrong_round, wrong_round_round_info)
    late_old = json.loads(json.dumps(meta))
    if warm["serials"]:
        late_old["followup"] = {
            "serial": warm["serials"][-1] if len(warm["serials"]) > 1 else warm["serials"][0],
            "fixtureIndex": 1, "at": int(meta["toolRequest"]["at"]) - 600000,
            "mode": "success", "followup": True, "toolIds": ["x-1"],
            "deliberateDisconnect": False, "responseEndsDone": True,
            "responseBytes": 10, "responseSha256": "a" * 64}
    results["late-old-row"] = run(late_old, round_info)
    reversed_order = json.loads(json.dumps(meta))
    reversed_order["followup"]["at"] = int(meta["toolRequest"]["at"]) - 50
    results["reversed-order"] = run(reversed_order, round_info)
    missing_followup = {"toolRequest": meta["toolRequest"]}
    results["missing-followup"] = run(missing_followup, round_info)
    wrong_ids = json.loads(json.dumps(meta))
    wrong_ids["followup"]["toolIds"] = ["foreign-A", "foreign-B", "foreign-C"]
    results["wrong-tool-ids"] = run(wrong_ids, round_info)
    out_path.write_text(json.dumps({"tree": str(tree), "results": results}, indent=1),
                        encoding="utf-8")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--work-tree", type=Path, default=ROOT / "work")
    parser.add_argument("--pristine-tree", type=Path, default=ROOT / "pristine-r2")
    parser.add_argument("--out", type=Path, default=ROOT / "checks" / "real-request-contract.json")
    parser.add_argument("--evidence-dir", type=Path)
    parser.add_argument("--worker", type=Path)
    parser.add_argument("--samples", type=Path)
    parser.add_argument("--worker-out", type=Path)
    args = parser.parse_args(argv)
    if args.worker:
        return worker(args.worker, args.samples, args.worker_out)

    evidence_dir = args.evidence_dir or (ROOT / "checks" / "real-server")
    if evidence_dir.exists():
        # never delete or reuse an evidence directory: pick the next owned suffix
        base = evidence_dir
        counter = 2
        while evidence_dir.exists():
            evidence_dir = base.with_name(base.name + "-run%d" % counter)
            counter += 1
    evidence_dir.mkdir(parents=True)
    log_dir = evidence_dir / "server-log"
    proc, port, server_argv = start_server(args.work_tree, log_dir)
    try:
        warm_first = post(port, [{"role": "system", "content": "fixture"},
                                 {"role": "user", "content": "C1R2 success"}])
        warm_calls = parse_tool_calls(warm_first["text"])
        warm_follow = post(port, [
            {"role": "system", "content": "fixture"},
            {"role": "user", "content": "C1R2 success"},
            {"role": "assistant", "content": [
                {"type": "toolCall", "id": call["id"], "name": call["name"],
                 "arguments": call["arguments"]} for call in warm_calls]},
        ] + [{"role": "tool", "tool_call_id": call["id"], "content": "FINAL-" + str(
            call["arguments"].get("label"))} for call in warm_calls])
        tool_first = post(port, [{"role": "system", "content": "fixture"},
                                 {"role": "user", "content": "C1R2 " + MODES}])
        tool_calls = parse_tool_calls(tool_first["text"])
        follow = post(port, [
            {"role": "system", "content": "fixture"},
            {"role": "user", "content": "C1R2 " + MODES},
            {"role": "assistant", "content": [
                {"type": "toolCall", "id": call["id"], "name": call["name"],
                 "arguments": call["arguments"]} for call in tool_calls]},
        ] + [{"role": "tool", "tool_call_id": call["id"], "content": "FINAL-" + str(
            call["arguments"].get("label"))} for call in tool_calls])
        if not tool_calls or len(tool_calls) != 3:
            raise SystemExit("expected three real tool calls, got %r" % (tool_calls,))
        rows = read_rows(log_dir)
        if len(rows) != 4:
            raise SystemExit("expected four real request rows, got %d" % len(rows))
        tool_row, follow_row = rows[2], rows[3]
        if tool_row.get("mode") != MODES or tool_row.get("followup") is not False \
                or follow_row.get("mode") != MODES or follow_row.get("followup") is not True:
            raise SystemExit("real rows do not match the tool-started stage: %r"
                             % ([{k: r.get(k) for k in ("serial", "mode", "followup")}
                                 for r in rows],))
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()

    samples = build_sample(rows, tool_calls, tool_row, follow_row, rows[:2])
    samples_path = evidence_dir / "real-sample.json"
    samples_path.write_text(json.dumps(samples, indent=1), encoding="utf-8")
    worker_outputs = {}
    for name, tree in (("pristine-r2", args.pristine_tree), ("r3", args.work_tree)):
        out_path = evidence_dir / ("worker-%s.json" % name)
        result = subprocess.run(
            [sys.executable, "-X", "utf8", "-B", str(Path(__file__).resolve()),
             "--worker", str(tree), "--samples", str(samples_path),
             "--worker-out", str(out_path)],
            cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=120)
        if result.returncode != 0:
            raise SystemExit("worker for %s failed: %s" % (name, result.stderr[-800:]))
        worker_outputs[name] = json.loads(out_path.read_text(encoding="utf-8"))["results"]

    client_checks = {
        "tool-request-status-200": tool_first["status"] == 200,
        "followup-status-200": follow["status"] == 200,
        "tool-request-client-bytes": tool_first["bytes"] == tool_row.get("responseBytes"),
        "tool-request-client-sha256": tool_first["sha256"] == tool_row.get("responseSha256"),
        "tool-request-ended": tool_first["endedWithDone"] is True,
        "followup-client-bytes": follow["bytes"] == follow_row.get("responseBytes"),
        "followup-client-sha256": follow["sha256"] == follow_row.get("responseSha256"),
        "followup-truncated": follow["endedWithDone"] is False,
        "two-distinct-serials": follow_row.get("serial") == tool_row.get("serial") + 1,
    }
    pristine = worker_outputs["pristine-r2"]
    r3 = worker_outputs["r3"]
    expected = {
        "client": client_checks,
        "r2_old_true_sample_wrongly_rejected":
            pristine["true-sample"]["ok"] is False
            and "followup-row-bound-to-round" in pristine["true-sample"]["failedChecks"],
        "r2_old_same_serial_wrongly_accepted":
            pristine["old-same-serial-shape"]["ok"] is True,
        "r3_true_sample_passes": r3["true-sample"]["ok"] is True,
        "r3_rejects_old_same_serial":
            r3["old-same-serial-shape"]["ok"] is False,
        "r3_rejects_wrong_round": r3["wrong-round"]["ok"] is False,
        "r3_rejects_late_old_row": r3["late-old-row"]["ok"] is False,
        "r3_rejects_reversed_order": r3["reversed-order"]["ok"] is False,
        "r3_rejects_missing_followup": r3["missing-followup"]["ok"] is False,
        "r3_rejects_wrong_tool_ids": r3["wrong-tool-ids"]["ok"] is False,
    }
    all_ok = all(expected["client"].values()) and all(
        value for key, value in expected.items() if key != "client")
    evidence = {
        "classification": "FACT: real local Node loopback requests (two actual HTTP "
                          "requests for the tool-started stage); the real verifier of the "
                          "sealed R2 tree and of the R3 tree consumes the real metadata; "
                          "no device, model or body content",
        "server": {"argv": server_argv, "cwd": str(ROOT), "port": port,
                   "logDir": str(log_dir), "rows": len(rows)},
        "requests": {
            "warmup": {"toolRequest": {k: warm_first.get(k) for k in
                                       ("status", "bytes", "sha256", "endedWithDone")},
                       "followup": {k: warm_follow.get(k) for k in
                                    ("status", "bytes", "sha256", "endedWithDone")},
                       "toolCallIds": [call["id"] for call in warm_calls]},
            "toolStarted": {"toolRequest": {k: tool_first.get(k) for k in
                                            ("status", "bytes", "sha256", "endedWithDone")},
                            "followup": {k: follow.get(k) for k in
                                         ("status", "bytes", "sha256", "endedWithDone")},
                            "toolCallIds": [call["id"] for call in tool_calls]},
        },
        "rows": rows,
        "sample": {"toolCallIds": samples["toolCallIds"],
                   "metadata": samples["metadata"],
                   "toolRequestIndex": tool_row.get("serial"),
                   "followupIndex": follow_row.get("serial")},
        "workerResults": worker_outputs,
        "expected": expected,
        "cliPathEvidence": "checks/cli-suite-r3.json (case-c-tools K3 bounded wait / K6 "
                           "target gate, same contract, end-to-end CLI run)",
        "allExpected": all_ok,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(evidence, indent=1, ensure_ascii=False),
                        encoding="utf-8")
    print(json.dumps({"allExpected": all_ok, "expected": expected}, indent=1))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
