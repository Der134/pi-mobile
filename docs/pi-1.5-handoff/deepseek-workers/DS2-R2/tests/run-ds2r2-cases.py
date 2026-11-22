#!/usr/bin/env python3
"""Public DS2-R2 no-device test entry (Python).

Runs the preserved 21-case suite and the new App-runner lifecycle/safety suite with the
same interpreter, propagates a non-zero exit code on any failure, and writes nothing
outside this tests/ directory (each suite writes its own results JSON next to itself).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = [
    "test_no_device_negatives.py",
    "test_app_runner_no_device.py",
]


def main():
    results = []
    for case in CASES:
        path = os.path.join(HERE, case)
        print("== %s ==" % case, flush=True)
        proc = subprocess.run([sys.executable, "-B", "-X", "utf8", path], cwd=HERE)
        results.append({"case": case, "exit": proc.returncode})
        print("== %s exit=%d ==" % (case, proc.returncode), flush=True)
    failed = [row["case"] for row in results if row["exit"] != 0]
    print({"cases": len(results), "failed": failed}, flush=True)
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
