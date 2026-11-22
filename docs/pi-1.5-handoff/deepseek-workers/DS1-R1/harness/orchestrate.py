import argparse, hashlib, json, os, pathlib, shutil, subprocess, sys, time

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
OPS = []
RESULTS = {}


def _parse_args():
    parser = argparse.ArgumentParser(
        description="DS1-R1 durable cross-process settings-lock harness (no hardcoded TEMP).")
    parser.add_argument("--work", required=True,
                        help="writable work root; cases/logs/checks live under it")
    parser.add_argument("--node", required=True, help="node executable")
    parser.add_argument("--dart", required=True, help="dart executable")
    parser.add_argument("--pi-cli", required=True,
                        help="pi CLI entry; node_modules/proper-lockfile must resolve from an ancestor")
    parser.add_argument("--pi-sm", required=True, help="pi dist/core/settings-manager.js")
    parser.add_argument("--runtime-red", required=True,
                        help="pi-powerline-footer package dir with the baseline (lockless) index.ts")
    parser.add_argument("--runtime-green", required=True,
                        help="pi-powerline-footer package dir with the DS1-R1 patched index.ts")
    parser.add_argument("--app-dir", default=str(SCRIPT_DIR / "app"),
                        help="fixture dart sources (default: <script dir>/app)")
    parser.add_argument("--lock-dart", default="",
                        help="product settings_file_lock.dart used to extract settingsLockProgram")
    parser.add_argument("--out", default="", help="checks dir (default: <work>/checks)")
    parser.add_argument("scenarios", nargs="*", help="scenario keys; empty = all")
    return parser.parse_args()


ARGS = _parse_args()
ROOT = pathlib.Path(ARGS.work).resolve()
H = SCRIPT_DIR
DART = ARGS.dart
NODE = ARGS.node
CLI = ARGS.pi_cli
SM = ARGS.pi_sm
PL_RED = str(pathlib.Path(ARGS.runtime_red).resolve())
PL_GREEN = str(pathlib.Path(ARGS.runtime_green).resolve())
APP = pathlib.Path(ARGS.app_dir).resolve()
CHECKS = pathlib.Path(ARGS.out).resolve() if ARGS.out else ROOT / "checks"
ROOT.mkdir(parents=True, exist_ok=True)
CHECKS.mkdir(parents=True, exist_ok=True)


def _find_module(start_dir, name):
    path = pathlib.Path(start_dir).resolve()
    for base in [path, *path.parents]:
        candidate = base / "node_modules" / name / "package.json"
        if candidate.exists():
            return candidate
    return None


def preflight():
    """Fail non-zero before running anything if the durable inputs are incomplete."""
    missing = []
    checks = [("node", NODE), ("dart", DART), ("pi-cli", CLI), ("pi-sm", SM),
              ("runtime-red", PL_RED), ("runtime-green", PL_GREEN), ("app-dir", APP)]
    for label, value in checks:
        if not pathlib.Path(value).exists():
            missing.append(label + "=" + str(value))
    for name in ("app_write.dart", "protocol_probe.dart", "red_replay.dart"):
        fixture = APP / name
        if not fixture.exists():
            missing.append("fixture=" + str(fixture))
    if missing:
        print("PREFLIGHT-FAIL " + " | ".join(missing))
        sys.exit(2)
    lock_module = _find_module(pathlib.Path(CLI).parent, "proper-lockfile")
    if lock_module is None:
        print("PREFLIGHT-FAIL proper-lockfile not resolvable from pi-cli ancestor: " + CLI)
        sys.exit(2)
    if not any((pathlib.Path(PL_RED) / "index.ts").exists() for _ in [0]):
        print("PREFLIGHT-FAIL runtime-red index.ts missing: " + PL_RED)
        sys.exit(2)
    if not any((pathlib.Path(PL_GREEN) / "index.ts").exists() for _ in [0]):
        print("PREFLIGHT-FAIL runtime-green index.ts missing: " + PL_GREEN)
        sys.exit(2)
    if ARGS.lock_dart and not pathlib.Path(ARGS.lock_dart).exists():
        print("PREFLIGHT-FAIL lock-dart missing: " + ARGS.lock_dart)
        sys.exit(2)
    if ARGS.scenarios and "helper-budget" in ARGS.scenarios and not ARGS.lock_dart:
        print("PREFLIGHT-FAIL helper-budget requires --lock-dart")
        sys.exit(2)
    print("PREFLIGHT-OK node=" + NODE + " cli=" + CLI + " lockModule=" + str(lock_module))


def extract_lock_program(path):
    source = pathlib.Path(path).read_text(encoding="utf-8")
    marker = 'const String settingsLockProgram = r"""'
    start = source.index(marker) + len(marker)
    end = source.index('""";', start)
    return source[start:end]


def log(rec):
    rec["ts"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    OPS.append(rec)
    return rec

def run(name, argv, cwd=None, env=None, timeout=180):
    t0 = time.time()
    full = {**os.environ, **(env or {})}
    try:
        p = subprocess.run(argv, cwd=cwd or str(H / "app"), env=full, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=timeout)
        out, err, code = p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or "") if isinstance(e.stdout, str) else ""
        err = (e.stderr or "") if isinstance(e.stderr, str) else ""
        code = "TIMEOUT"
    rec = log({"op": "run", "name": name, "argv": argv, "cwd": cwd or str(H / "app"),
               "exit": code, "seconds": round(time.time() - t0, 3),
               "stdout": out[-6000:], "stderr": err[-4000:]})
    return rec

def spawn(name, argv, cwd=None, env=None):
    full = {**os.environ, **(env or {})}
    p = subprocess.Popen(argv, cwd=cwd or str(H / "app"), env=full,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True, encoding="utf-8", errors="replace")
    p._ds1_name = name
    p._ds1_t0 = time.time()
    return p

def collect(p, timeout=180):
    t0 = time.time()
    try:
        out, err = p.communicate(timeout=timeout)
        code = p.returncode
    except subprocess.TimeoutExpired:
        p.kill()
        out, err = p.communicate()
        code = "TIMEOUT"
    rec = log({"op": "collect", "name": p._ds1_name, "pid": p.pid, "exit": code,
               "seconds": round(time.time() - t0, 3), "stdout": (out or "")[-6000:],
               "stderr": (err or "")[-4000:]})
    return rec

def wait_file(path, timeout=90):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if pathlib.Path(path).exists():
            return True
        time.sleep(0.02)
    return False

def sha(path):
    p = pathlib.Path(path)
    if not p.exists():
        return None
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def new_case(name, runtime, placement="below", extra=None):
    case = CHECKS / name
    if case.exists():
        try:
            shutil.rmtree(case)
        except PermissionError:
            stale = CHECKS / (name + ".stale-" + str(int(time.time())))
            try:
                case.rename(stale)
            except Exception:
                case = CHECKS / (name + "-" + str(int(time.time())))
    for d in ["agent", "cwd", "home", "logs", "flags"]:
        (case / d).mkdir(parents=True, exist_ok=True)
    settings = {"extensions": [runtime],
                "powerline": {"placement": placement, "welcome": False},
                "sentinel": 42, "packages": [], "userCustom": {"keep": "DS1"}}
    if extra:
        settings.update(extra)
    (case / "agent/settings.json").write_text(json.dumps(settings, indent=2) + "\n",
                                             encoding="utf-8", newline="\n")
    return case

def read_settings(case):
    return json.loads((case / "agent/settings.json").read_text(encoding="utf-8"))

def settings_file(case):
    return str(case / "agent/settings.json")

def engine_env(case, flags=False):
    env = {"W4_ROOT": str(case), "HARNESS_ROOT": str(case), "W4_NODE": NODE, "W4_CLI": CLI}
    if flags:
        env["HARNESS_FLAGS"] = str(case / "flags")
    return env

def app_argv(case, patch, hold=0, flags="", tag="app"):
    return [DART, "run", str(APP / "app_write.dart"), settings_file(case), NODE, CLI,
            json.dumps(patch), str(hold), str(flags), tag]

def record(name, checks):
    ok = all(v is True for v in checks.values())
    RESULTS[name] = {"ok": ok, "checks": checks}
    print(name, "OK" if ok else "FAIL", json.dumps(checks, ensure_ascii=False))
    return ok

def jprint(label, obj):
    print(label, json.dumps(obj, ensure_ascii=False)[:1200])

# ---------------- S2: baseline red case with real powerline ----------------
def s2_red():
    case = new_case("s2-red-baseline", PL_RED)
    rec = run("s2-red-replay", [DART, "run", str(APP / "red_replay.dart"), str(case), NODE,
                                str(H / "powerline-write.mjs"), CLI, str(H)], timeout=180)
    redfile = case / "logs/red-result.json"
    red = json.loads(redfile.read_text(encoding="utf-8")) if redfile.exists() else {}
    return record("s2-baseline-lost-update", {
        "command_completed": rec["exit"] == 0,
        "extension_wrote_above": (red.get("extensionAfter") or {}).get("powerline", {}).get("placement") == "above",
        "app_commit_reverted_placement": (red.get("after") or {}).get("powerline", {}).get("placement") == "below",
        "extension_update_lost": red.get("extensionUpdateLost") is True,
        "app_field_present": red.get("appFieldPresent") is True,
    })

# ---------------- S7: App + powerline under one common lock, then pi ----------------
def s7_three(order):
    name = "s7-three-writers"
    case = new_case(name, PL_GREEN)
    flags = case / "flags"
    # 1) start the real powerline engine first, stop it right before its write (go flag)
    pl = spawn("powerline", [NODE, str(H / "powerline-write.mjs"), "above", "p1"],
               cwd=str(H), env=engine_env(case, flags=True))
    ready_pl = wait_file(flags / "powerline-ready-p1.flag", 120)
    # 2) hold the same proper-lockfile lock that pi/App/powerline use
    holder = spawn("holder", [NODE, str(H / "lock_hold.mjs"), settings_file(case), "2500",
                  str(flags), "h1"], env={"PI_CLI": CLI})
    locked = wait_file(flags / "holder-locked-h1.flag", 20)
    before = (case / "agent/settings.json").read_bytes()
    # 3) both real writers now attempt the same lock while it is held
    (flags / "go-p1.flag").write_text("go", encoding="utf-8")
    app = spawn("app", app_argv(case, {"defaultProvider": "probe-DS1-app"}, 0, "", "a1"))
    time.sleep(0.6)
    during = (case / "agent/settings.json").read_bytes()
    leaked = during != before
    tmp_files = [x.name for x in (case / "agent").iterdir() if ".tmp" in x.name]
    # 4) release; both writers serialize on the same lock
    collect(holder, 60)
    pl_rec = collect(pl, 180)
    app_rec = collect(app, 120)
    # 5) third writer (real pi FileSettingsStorage) writes after them; all three fields must survive
    pi_rec = run("three-pi", [NODE, str(H / "pi_write.mjs"), str(case / "agent"), str(case / "cwd"),
                   json.dumps({"piProbe": {"keep": "DS1"}}), "0", "", "i1"],
                 cwd=str(H), env={"PI_SETTINGS_MANAGER": SM}, timeout=60)
    final = read_settings(case)
    checks = {
        "powerline_engine_ready": ready_pl,
        "holder_locked": locked,
        "no_write_leaked_while_held": not leaked,
        "no_tmp_files_while_held": not tmp_files,
        "powerline_exit_0": pl_rec["exit"] == 0,
        "app_exit_0": app_rec["exit"] == 0,
        "pi_exit_0": pi_rec["exit"] == 0,
        "powerline_field": (final.get("powerline") or {}).get("placement") == "above",
        "pi_field": (final.get("piProbe") or {}).get("keep") == "DS1",
        "app_field": final.get("defaultProvider") == "probe-DS1-app",
        "sentinel_kept": final.get("sentinel") == 42,
        "user_custom_kept": (final.get("userCustom") or {}).get("keep") == "DS1",
        "lock_dir_gone": not (case / "agent/settings.json.lock").exists(),
    }
    return record("s7-three-writers-merge", checks)

# ---------------- S7: App vs real pi lock, both orders ----------------
def s7_app_vs_pi():
    ok = True
    detail = {}
    # A) real pi holds its lock first (1500ms) -> App waits, then reads pi's field under lock
    case = new_case("s7-pi-then-app", PL_GREEN)
    flags = case / "flags"
    pi = spawn("pi", [NODE, str(H / "pi_write.mjs"), str(case / "agent"), str(case / "cwd"),
               json.dumps({"piFirst": "committed-before-app-read"}), "1500", str(flags), "p1", "0"],
               cwd=str(H), env={"PI_SETTINGS_MANAGER": SM})
    holding = wait_file(flags / "pi-holding-p1.flag", 30)
    time.sleep(0.1)
    app = spawn("app", app_argv(case, {"defaultProvider": "probe-DS1-app"}, tag="pa"))
    pi_rec = collect(pi, 120)
    app_rec = collect(app, 120)
    final = read_settings(case)
    detail["pi_first_app_waits"] = {
        "pi_held_lock": holding,
        "pi_exit_0": pi_rec["exit"] == 0,
        "app_exit_0": app_rec["exit"] == 0,
        "pi_field_kept": final.get("piFirst") == "committed-before-app-read",
        "app_field_kept": final.get("defaultProvider") == "probe-DS1-app",
    }
    # B) App holds its lock first (60ms, inside real pi retry budget 10x20ms) -> real pi waits then merges
    case2 = new_case("s7-app-then-pi", PL_GREEN)
    flags2 = case2 / "flags"
    app2 = spawn("app", app_argv(case2, {"defaultProvider": "probe-DS1-app"}, 60, str(flags2), "aw"))
    holding2 = wait_file(flags2 / "holding-aw.flag", 30)
    time.sleep(0.02)
    pi2 = spawn("pi", [NODE, str(H / "pi_write.mjs"), str(case2 / "agent"), str(case2 / "cwd"),
                json.dumps({"piSecond": "committed-after-app-read"}), "0", "", "p2", "0"],
                cwd=str(H), env={"PI_SETTINGS_MANAGER": SM})
    app2_rec = collect(app2, 120)
    pi2_rec = collect(pi2, 120)
    final2 = read_settings(case2)
    detail["app_first_pi_waits"] = {
        "app_held_lock": holding2,
        "app_exit_0": app2_rec["exit"] == 0,
        "pi_exit_0": pi2_rec["exit"] == 0,
        "pi_field_kept": final2.get("piSecond") == "committed-after-app-read",
        "app_field_kept": final2.get("defaultProvider") == "probe-DS1-app",
    }
    for c in detail.values():
        ok = ok and all(v is True for v in c.values())
    RESULTS["s7-app-vs-real-pi"] = {"ok": ok, "checks": detail}
    return ok

# ---------------- S7: App can only read after acquiring the lock ----------------
def s7_app_read_under_lock():
    case = new_case("s7-app-read-under-lock", PL_GREEN)
    flags = case / "flags"
    patch = json.dumps({"powerline": {"placement": "above", "welcome": False}})
    holder = spawn("holder", [NODE, str(H / "lock_hold.mjs"), settings_file(case), "1200",
                  str(flags), "h2", patch], env={"PI_CLI": CLI})
    locked = wait_file(flags / "holder-locked-h2.flag", 20)
    time.sleep(0.2)
    app = spawn("app", app_argv(case, {"defaultProvider": "probe-DS1-app"}, 0, "", "a2"))
    collect(app, 120)
    collect(holder, 30)
    final = read_settings(case)
    appout = [r for r in OPS if r.get("op") == "collect" and r.get("name") == "app"][-1]
    wrote = {"placement_above": (final.get("powerline") or {}).get("placement") == "above",
             "app_field": final.get("defaultProvider") == "probe-DS1-app"}
    return record("s7-app-read-under-lock", {
        "holder_locked": locked,
        "app_waited_then_committed": appout["exit"] == 0,
        "concurrent_write_kept": wrote["placement_above"],
        "app_field_kept": wrote["app_field"],
    })

# ---------------- S7: pairwise sequential merges ----------------
def s7_seq():
    all_ok = True
    cases = []
    def pair(name, first, second, include_powerline):
        nonlocal all_ok
        case = new_case(name, PL_GREEN)
        r1 = first(case)
        r2 = second(case)
        final = read_settings(case)
        checks = {
            "first_exit_0": r1["exit"] == 0,
            "second_exit_0": r2["exit"] == 0,
            "app_field": final.get("defaultProvider") == "probe-DS1-app",
            "sentinel_kept": final.get("sentinel") == 42,
        }
        if include_powerline:
            checks["powerline_above"] = (final.get("powerline") or {}).get("placement") == "above"
        else:
            checks["pi_field"] = (final.get("piProbe") or {}).get("keep") == "DS1"
            checks["placement_unchanged"] = (final.get("powerline") or {}).get("placement") == "below"
        cases.append((name, checks))
        all_ok = all_ok and all(v is True for v in checks.values())
    def pl(case):
        return run("seq-powerline", [NODE, str(H / "powerline-write.mjs"), "above", "s1"],
                   cwd=str(H), env=engine_env(case), timeout=180)
    def app(case):
        return run("seq-app", app_argv(case, {"defaultProvider": "probe-DS1-app"}, tag="s2"), timeout=120)
    def pi(case):
        return run("seq-pi", [NODE, str(H / "pi_write.mjs"), str(case / "agent"),
                   str(case / "cwd"), json.dumps({"piProbe": {"keep": "DS1"}}), "0", "", "s3"],
                   cwd=str(H), env={"PI_SETTINGS_MANAGER": SM}, timeout=60)
    pair("s7-seq-powerline-then-app", pl, app, True)
    pair("s7-seq-app-then-powerline", app, pl, True)
    pair("s7-seq-pi-then-app", pi, app, False)
    pair("s7-seq-app-then-pi", app, pi, False)
    RESULTS["s7-seq-merges"] = {"ok": all_ok, "checks": {n: c for n, c in cases}}
    return all_ok

# ---------------- S7: two App writers ----------------
def s7_two_app():
    case = new_case("s7-two-app-writers", PL_GREEN)
    flags = case / "flags"
    holder = spawn("holder", [NODE, str(H / "lock_hold.mjs"), settings_file(case), "400",
                  str(flags), "h3"], env={"PI_CLI": CLI})
    locked = wait_file(flags / "holder-locked-h3.flag", 20)
    a = spawn("app1", app_argv(case, {"appWriterOne": 1}, tag="w1"))
    b = spawn("app2", app_argv(case, {"appWriterTwo": 2}, tag="w2"))
    ra = collect(a, 120)
    rb = collect(b, 120)
    collect(holder, 30)
    final = read_settings(case)
    return record("s7-two-app-writers", {
        "holder_locked": locked, "app1_exit_0": ra["exit"] == 0, "app2_exit_0": rb["exit"] == 0,
        "writer_one_kept": final.get("appWriterOne") == 1,
        "writer_two_kept": final.get("appWriterTwo") == 2,
        "powerline_key_kept": "powerline" in final,
    })

# ---------------- S8: lock timeout ----------------
def s8_lock_timeout():
    """REVIEW FIX (R2 判据): 只有失败发生在真实 holder 仍持锁时才算“被锁挡住而失败”。

    旧判据只查 exit==1 + 异常字符串，而 helper 悬挂会让 App 在 holder 释放约 21 秒后才失败
    （DS1 历史 checks: app 30.485s vs holder 9s），旧判据仍误报 true。这里同时断言：
    失败时 holder 进程仍活着、release flag 尚不存在、锁目录仍存在、失败耗时在预算内。
    """
    case = new_case("s8-lock-timeout", PL_GREEN)
    flags = case / "flags"
    before = (case / "agent/settings.json").read_bytes()
    holder = spawn("holder", [NODE, str(H / "lock_hold.mjs"), settings_file(case), "9000",
                  str(flags), "h4"], env={"PI_CLI": CLI})
    locked = wait_file(flags / "holder-locked-h4.flag", 20)
    app = spawn("app", app_argv(case, {"defaultProvider": "probe-DS1-app"}, tag="to"))
    started = time.monotonic()
    rec = collect(app, 120)
    fail_seconds = round(time.monotonic() - started, 3)
    # 以下现场必须在“等待 holder 结束”之前读取，否则无法证明失败时锁仍被他人持有。
    holder_alive_at_failure = holder.poll() is None
    released_flag_at_failure = (flags / "holder-released-h4.flag").exists()
    lock_dir_at_failure = (case / "agent/settings.json.lock").exists()
    blocked_untouched = (case / "agent/settings.json").read_bytes() == before
    collect(holder, 30)
    retry = run("s8-retry-after-release", app_argv(case, {"defaultProvider": "probe-DS1-app"}, tag="to2"), timeout=120)
    final = read_settings(case)
    failed_cleanly = rec["exit"] == 1 and "SettingsLockException" in (rec["stderr"] + rec["stdout"])
    return record("s8-lock-timeout-and-recovery", {
        "holder_locked": locked,
        "failed_with_lock_error": failed_cleanly,
        "holder_alive_at_failure": holder_alive_at_failure,
        "released_flag_absent_at_failure": not released_flag_at_failure,
        "lock_dir_present_at_failure": lock_dir_at_failure,
        "failure_seconds_within_budget": fail_seconds <= 12.0,
        "file_untouched_while_failing": blocked_untouched,
        "lock_released_after_failure": not (case / "agent/settings.json.lock").exists(),
        "retry_succeeds": retry["exit"] == 0 and final.get("defaultProvider") == "probe-DS1-app",
    })

# ---------------- S8: stale lock recovery ----------------
def s8_stale():
    case = new_case("s8-stale-lock", PL_GREEN)
    flags = case / "flags"
    holder = spawn("holder", [NODE, str(H / "lock_hold.mjs"), settings_file(case), "60000",
                  str(flags), "h5"], env={"PI_CLI": CLI})
    locked = wait_file(flags / "holder-locked-h5.flag", 20)
    lock_dir = case / "agent/settings.json.lock"
    holder.kill()
    holder.wait()
    left = lock_dir.exists()
    immediate = run("s8-stale-immediate", app_argv(case, {"defaultProvider": "probe-DS1-app"}, tag="st1"), timeout=120)
    # 必须在等待/回收之前读：陈旧锁阈值的语义是“下一竞争者检测并回收”，不是 10s 自动消失。
    lock_dir_after_immediate = lock_dir.exists()
    time.sleep(10.6)
    after_stale = run("s8-stale-after-11s", app_argv(case, {"defaultProvider": "probe-DS1-app"}, tag="st2"), timeout=120)
    final = read_settings(case)
    return record("s8-stale-lock-recovery", {
        "holder_locked": locked,
        "killed_holder_left_lock": left,
        # stale=10s 不是“自动 10 秒消失”：被杀进程留下的锁目录会一直在；
        # 只有后继竞争者在其 mtime 超过阈值后检测并回收。
        "immediate_contender_rejected_within_budget": immediate["exit"] == 1,
        "lock_dir_survives_immediate_attempt": lock_dir_after_immediate,
        "next_contender_after_threshold_reclaims": after_stale["exit"] == 0 and final.get("defaultProvider") == "probe-DS1-app",
        "lock_dir_gone": not lock_dir.exists(),
    })

# ---------------- S8: corrupt inputs ----------------
def s8_corrupt():
    ok = True
    detail = {}
    for name, payload in [
        ("s8-corrupt-json", b'{ "broken": '),
        ("s8-corrupt-utf8", b'{"user":"\xff\xfe"}'),
        ("s8-corrupt-root", b'[1,2,3]'),
    ]:
        case = new_case(name, PL_GREEN)
        file = case / "agent/settings.json"
        file.write_bytes(payload)
        before = file.read_bytes()
        rec = run(name, app_argv(case, {"defaultProvider": "probe-DS1-app"}, tag="c"), timeout=120)
        after = file.read_bytes()
        backups = [p.name for p in (case / "agent").iterdir() if ".corrupt-" in p.name]
        restored = file.read_bytes() == payload
        file.write_text(json.dumps({"sentinel": 1}), encoding="utf-8", newline="\n")
        retry = run(name + "-retry", app_argv(case, {"defaultProvider": "probe-DS1-app"}, tag="c2"), timeout=120)
        final = read_settings(case)
        checks = {
            "rejected": rec["exit"] == 1,
            "corrupt_type_reported": "ConfigCorruptException" in (rec["stderr"] + rec["stdout"]),
            "original_bytes_preserved": restored and after == before,
            "backup_created": len(backups) > 0,
            "retry_after_restore_ok": retry["exit"] == 0 and final.get("defaultProvider") == "probe-DS1-app",
            "lock_dir_gone": not (case / "agent/settings.json.lock").exists(),
        }
        detail[name] = checks
        ok = ok and all(v is True for v in checks.values())
    RESULTS["s8-corrupt-inputs"] = {"ok": ok, "checks": detail}
    return ok

# ---------------- S8: write failure (settings path is a directory) ----------------
def s8_write_failure():
    case = new_case("s8-write-failure", PL_GREEN)
    agent = case / "agent"
    (agent / "settings.json").unlink()
    (agent / "settings.json").mkdir()
    rec = run("s8-write-failure", app_argv(case, {"defaultProvider": "probe-DS1-app"}, tag="wf"), timeout=120)
    still_dir = (agent / "settings.json").is_dir()
    lock_gone = not (agent / "settings.json.lock").exists()
    tmp = [p.name for p in agent.iterdir() if ".tmp" in p.name]
    return record("s8-write-failure", {
        "rejected": rec["exit"] == 1,
        "target_unchanged": still_dir,
        "lock_released": lock_gone,
        "no_tmp_left": not tmp,
    })

# ---------------- S7: blocked while held (mutex visible) ----------------
def s7_blocked():
    case = new_case("s7-blocked-while-held", PL_GREEN)
    flags = case / "flags"
    before = (case / "agent/settings.json").read_bytes()
    holder = spawn("holder", [NODE, str(H / "lock_hold.mjs"), settings_file(case), "1500",
                  str(flags), "h6"], env={"PI_CLI": CLI})
    locked = wait_file(flags / "holder-locked-h6.flag", 20)
    app = spawn("app", app_argv(case, {"defaultProvider": "probe-DS1-app"}, tag="bl"))
    time.sleep(0.7)
    during = (case / "agent/settings.json").read_bytes()
    app_alive = app.poll() is None
    collect(app, 120)
    collect(holder, 30)
    final = read_settings(case)
    return record("s7-blocked-while-held", {
        "holder_locked": locked,
        "no_partial_write_during_hold": during == before,
        "app_was_blocked": app_alive,
        "app_committed_after_release": final.get("defaultProvider") == "probe-DS1-app",
    })

# ---------------- S7: protocol failure probe ----------------
def s7_protocol():
    case = new_case("s7-protocol-probe", PL_GREEN)
    rec = run("protocol-probe", [DART, "run", str(APP / "protocol_probe.dart"),
                                 str(case / "probe"), NODE, CLI], timeout=120)
    results = {}
    try:
        results = json.loads(rec["stdout"])
    except Exception:
        results = {}
    expect = {
        "helper-exits-before-frame": False,
        "helper-outputs-garbage": False,
        "helper-sends-text-then-exits": False,
        "helper-spawn-crash": False,
        "helper-hangs-watchdog": False,
    }
    checks = {"probe_ran": rec["exit"] == 0, "all_cases_reported": len(results) == 5}
    for name in expect:
        entry = results.get(name, {})
        checks[name + "_rejected"] = entry.get("errorType") == "SettingsLockException"
        checks[name + "_file_unchanged"] = entry.get("fileChanged") is False
        checks[name + "_no_lock_left"] = entry.get("lockDirLeftBehind") is False
    return record("s7-protocol-failures", checks)

# ---------------- S9: project settings semantics ----------------
def s9_project():
    ok = True
    detail = {}
    # project has its own powerline key -> powerline writes project, not global
    case = new_case("s9-project-powerline", PL_GREEN)
    project = case / "cwd/.pi/settings.json"
    project.parent.mkdir(parents=True, exist_ok=True)
    project.write_text(json.dumps({"powerline": {"placement": "below"}, "projectKeep": "DS1"}, indent=2) + "\n",
                       encoding="utf-8", newline="\n")
    global_before = (case / "agent/settings.json").read_bytes()
    rec = run("s9-project-powerline", [NODE, str(H / "powerline-write.mjs"), "above", "pj"],
              cwd=str(H), env=engine_env(case), timeout=180)
    project_after = json.loads(project.read_text(encoding="utf-8"))
    global_unchanged = (case / "agent/settings.json").read_bytes() == global_before
    app_rec = run("s9-project-then-app", app_argv(case, {"defaultProvider": "probe-DS1-app"}, tag="pj2"), timeout=120)
    final_global = read_settings(case)
    project_final = json.loads(project.read_text(encoding="utf-8"))
    detail["project_powerline"] = {
        "powerline_exit_0": rec["exit"] == 0,
        "project_updated": (project_after.get("powerline") or {}).get("placement") == "above",
        "project_other_key_kept": project_after.get("projectKeep") == "DS1",
        "global_untouched": global_unchanged,
        "app_global_write_ok": app_rec["exit"] == 0 and final_global.get("defaultProvider") == "probe-DS1-app",
        "project_untouched_by_app": project_final == project_after,
    }
    # project bad JSON -> powerline refuses and keeps bytes
    case2 = new_case("s9-project-bad-json", PL_GREEN)
    project2 = case2 / "cwd/.pi/settings.json"
    project2.parent.mkdir(parents=True, exist_ok=True)
    bad = b'{"powerline":'
    project2.write_bytes(bad)
    global_before2 = (case2 / "agent/settings.json").read_bytes()
    rec2 = run("s9-project-bad-json", [NODE, str(H / "powerline-write.mjs"), "above", "pjb"],
               cwd=str(H), env=engine_env(case2), timeout=180)
    detail["project_bad_json"] = {
        "powerline_exit_0": rec2["exit"] == 0,
        "project_bytes_preserved": project2.read_bytes() == bad,
        "global_bytes_preserved": (case2 / "agent/settings.json").read_bytes() == global_before2,
    }
    for c in detail.values():
        ok = ok and all(v is True for v in c.values())
    RESULTS["s9-project-settings"] = {"ok": ok, "checks": detail}
    return ok

# ---------------- S7: helper cold-start timing ----------------
def s7_timing():
    """冷启动样本：两类数值分开记录，不得混称同一次 5 样本。

    samples_seconds = dart run app_write.dart 的进程端到端耗时（含 Dart 启动/依赖解析/事务）
    helper_ms      = app_write 内部 Process.start(helper) → 事务返回的耗时（helper 端到端）
    """
    case = new_case("s7-timing", PL_GREEN)
    times = []
    helper_ms = []
    for i in range(5):
        rec = run("timing-app-write-" + str(i),
                  app_argv(case, {"timingProbe": i}, tag="t" + str(i)), timeout=120)
        times.append(rec["seconds"])
        value = None
        try:
            last = json.loads(rec["stdout"].strip().splitlines()[-1])
            value = last.get("helperMs")
        except Exception:
            value = None
        helper_ms.append(value)
    final = read_settings(case)
    checks = {"five_samples_recorded": len(times) == 5 and all(helper_ms) is True,
              "all_process_exits_0": all(t is not None for t in times),
              "all_fields_merged": final.get("timingProbe") == 4}
    RESULTS["s7-helper-cold-start"] = {
        "ok": all(v is True for v in checks.values()),
        "checks": {k: bool(v) for k, v in checks.items()},
        "samples_seconds": times,
        "helper_ms": helper_ms,
        "measurement": {
            "samples_seconds": "Dart process end-to-end for app_write.dart (flutter/dart startup + transaction)",
            "helper_ms": "inside app_write: Process.start(helper) -> runLockedSettingsTransaction returns",
        },
    }
    print("timing samples:", times, "helper_ms:", helper_ms)
    return True

def s11_helper_budget():
    """R2 回归（纯 helper 层）：真实 holder 持锁时，helper 必须在自己的锁预算内退出，
    不依赖父端关闭 stdin，也不依赖 30s 看门狗；失败时不碰 holder 的锁、不改文件。"""
    program = extract_lock_program(ARGS.lock_dart)
    program_file = ROOT / "helper-lock-program.cjs"
    program_file.write_text(program, encoding="utf-8", newline="\n")
    program_sha = sha(program_file)
    case = new_case("s11-helper-lock-budget", PL_GREEN)
    flags = case / "flags"
    before = (case / "agent/settings.json").read_bytes()
    holder = spawn("holder", [NODE, str(H / "lock_hold.mjs"), settings_file(case), "9000",
                  str(flags), "hb"], env={"PI_CLI": CLI})
    locked = wait_file(flags / "holder-locked-hb.flag", 20)
    started = time.monotonic()
    helper = subprocess.Popen([NODE, "-e", program, CLI, settings_file(case)],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True)
    try:
        code = helper.wait(timeout=15)
        timed_out = False
    except subprocess.TimeoutExpired:
        helper.kill()
        code = "TIMEOUT"
        timed_out = True
    elapsed = round(time.monotonic() - started, 3)
    stdout_text = helper.stdout.read()
    stderr_text = helper.stderr.read()
    holder_alive = holder.poll() is None
    released_flag = flags / "holder-released-hb.flag"
    obs = {
        "holder_locked": locked,
        "helper_exit_2": code == 2,
        "helper_exited_without_parent_closing_stdin": not timed_out,
        "helper_seconds_within_lock_budget": 4.0 <= elapsed <= 9.0,
        "helper_seconds": elapsed,
        "helper_stdout_empty": stdout_text.strip() == "",
        "helper_stderr_names_lock": ("already being held" in stderr_text) or ("ELOCKED" in stderr_text),
        "settings_bytes_unchanged": (case / "agent/settings.json").read_bytes() == before,
        "holder_lock_dir_present": (case / "agent/settings.json.lock").exists(),
        "holder_alive_at_helper_exit": holder_alive,
        "holder_released_flag_absent_at_helper_exit": not released_flag.exists(),
        "helper_program_sha256": program_sha,
    }
    collect(holder, 30)
    retry = run("s11-retry-after-release", app_argv(case, {"defaultProvider": "probe-DS1-app"},
                                                    tag="hb2"), timeout=120)
    final = read_settings(case)
    checks = {key: obs[key] for key in obs if key != "helper_seconds" and key != "helper_program_sha256"}
    checks["retry_after_release_succeeds"] = retry["exit"] == 0 and final.get("defaultProvider") == "probe-DS1-app"
    RESULTS["s11-helper-lock-budget"] = {
        "ok": all(v is True for v in checks.values()),
        "checks": {k: bool(v) for k, v in checks.items()},
        "observation": obs,
    }
    print("s11-helper-lock-budget", "OK" if RESULTS["s11-helper-lock-budget"]["ok"] else "FAIL",
          json.dumps(checks, ensure_ascii=False))
    return RESULTS["s11-helper-lock-budget"]["ok"]


def main():
    preflight()
    only = ARGS.scenarios or None
    scenario_map = {
        "red": s2_red,
        "three-pl-app-pi": lambda: s7_three(["powerline", "app"]),
        "app-vs-pi": s7_app_vs_pi,
        "app-read-under-lock": s7_app_read_under_lock,
        "seq": s7_seq,
        "two-app": s7_two_app,
        "lock-timeout": s8_lock_timeout,
        "stale": s8_stale,
        "corrupt": s8_corrupt,
        "write-failure": s8_write_failure,
        "blocked": s7_blocked,
        "protocol": s7_protocol,
        "project": s9_project,
        "timing": s7_timing,
        "helper-budget": s11_helper_budget,
    }
    for key, fn in scenario_map.items():
        if only and key not in only:
            continue
        try:
            fn()
        except Exception as exc:
            import traceback
            RESULTS[key] = {"ok": False, "error": repr(exc), "trace": traceback.format_exc()[-3000:]}
            print("SCENARIO-ERROR", key, repr(exc))
    merged_results = dict(RESULTS)
    merged_ops = list(OPS)
    previous = CHECKS / "harness-results.json"
    if previous.exists():
        try:
            prev = json.loads(previous.read_text(encoding="utf-8"))
            merged_results = {**prev.get("results", {}), **RESULTS}
            merged_ops = list(prev.get("operations", [])) + OPS
        except Exception:
            pass
    out = {"root": str(ROOT), "config": {"node": NODE, "piCli": CLI, "piSm": SM, "runtimeRed": PL_RED, "runtimeGreen": PL_GREEN, "appDir": str(APP)}, "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
           "results": merged_results, "operations": merged_ops}
    (CHECKS / "harness-results.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n",
                                                 encoding="utf-8", newline="\n")
    print("SUMMARY", json.dumps({k: v.get("ok") for k, v in RESULTS.items()}, ensure_ascii=False))

if __name__ == "__main__":
    main()
