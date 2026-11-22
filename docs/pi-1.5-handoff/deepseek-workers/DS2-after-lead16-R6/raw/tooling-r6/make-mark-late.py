#!/usr/bin/env python
"""Round-5: derive a "late" mark fixture that waits for an external user message.

The mark phases are gated on a TS6133 identity from lens_diagnostics, but calling
lens_diagnostics while tsserver is still starting hangs. This variant does not auto-send
the initial message; the harness waits until pi-lens reports LSP Active, then sends the
first user message through the real composer, so phase 0 runs against a warm LSP.
"""
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "work", "device-config", "mark-matrix.ts")
OUT = os.path.join(ROOT, "work", "device-config", "mark-late.ts")
CHECK = os.path.join(ROOT, "checks", "P10-mark-late-fixture.json")


def main():
    text = open(SRC, "r", encoding="utf-8").read()
    pattern = re.compile(
        r"        if \(ok === true\) pi\.sendUserMessage\('Run DS6 fixed-candidate lens matrix\.'\);\n")
    text, count = pattern.subn(
        "        log('await_user_message', { modelOk: ok });\n", text, count=1)
    if count != 1:
        raise SystemExit("sendUserMessage replacement count %d" % count)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    data = open(OUT, "rb").read()
    result = {"source": SRC, "output": OUT, "bytes": len(data),
              "sha256": hashlib.sha256(data).hexdigest(),
              "waitsForUserMessage": "await_user_message" in text}
    with open(CHECK, "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
