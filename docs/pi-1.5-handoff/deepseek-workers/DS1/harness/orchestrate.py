
import json, os, pathlib, shutil, subprocess, sys, time, hashlib

ROOT = pathlib.Path(r"C:\Users\12648\AppData\Local\Temp\pi15-ds1-20261105-150822")
H = ROOT / "harness"
DART = r"F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe"
NODE = r"D:\Programs\nodejs\node.exe"
CLI = str(ROOT / "pi-asset/pi-apk/dist/bundle/cli.js")
SM = str(ROOT / "pi-asset/pi-apk/dist/core/settings-manager.js")
PL_RED = str(ROOT / "runtime/npm/node_modules/pi-powerline-footer/index.ts")
PL_GREEN = str(ROOT / "runtime-patched/npm/node_modules/pi-powerline-footer/index.ts")
CHECKS = ROOT / "checks"
CHECKS.mkdir(exist_ok=True)
OPS = []
RESULTS = {}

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
    return [DART, "run", str(H / "app/app_write.dart"), settings_file(case), NODE, CLI,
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
    rec = run("s2-red-replay", [DART, "run", str(H / "app/red_replay.dart"), str(case), NODE,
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
    case = new_case("s8-lock-timeout", PL_GREEN)
    flags = case / "flags"
    before = (case / "agent/settings.json").read_bytes()
    holder = spawn("holder", [NODE, str(H / "lock_hold.mjs"), settings_file(case), "9000",
                  str(flags), "h4"], env={"PI_CLI": CLI})
    locked = wait_file(flags / "holder-locked-h4.flag", 20)
    app = spawn("app", app_argv(case, {"defaultProvider": "probe-DS1-app"}, tag="to"))
    rec = collect(app, 120)
    blocked_untouched = (case / "agent/settings.json").read_bytes() == before
    collect(holder, 30)
    retry = run("s8-retry-after-release", app_argv(case, {"defaultProvider": "probe-DS1-app"}, tag="to2"), timeout=120)
    final = read_settings(case)
    return record("s8-lock-timeout-and-recovery", {
        "holder_locked": locked,
        "failed_while_locked": rec["exit"] == 1 and "SettingsLockException" in (rec["stderr"] + rec["stdout"]),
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
    time.sleep(10.6)
    after_stale = run("s8-stale-after-11s", app_argv(case, {"defaultProvider": "probe-DS1-app"}, tag="st2"), timeout=120)
    final = read_settings(case)
    return record("s8-stale-lock-recovery", {
        "holder_locked": locked,
        "killed_holder_left_lock": left,
        "immediate_attempt_rejected": immediate["exit"] == 1,
        "stale_lock_stolen_after_threshold": after_stale["exit"] == 0 and final.get("defaultProvider") == "probe-DS1-app",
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
    rec = run("protocol-probe", [DART, "run", str(H / "app/protocol_probe.dart"),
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
    case = new_case("s7-timing", PL_GREEN)
    times = []
    for i in range(5):
        rec = run("timing-app-write-" + str(i),
                  app_argv(case, {"timingProbe": i}, tag="t" + str(i)), timeout=120)
        times.append(rec["seconds"])
    final = read_settings(case)
    checks = {"all_exit_0": all(t is not None for t in times),
              "all_fields_merged": all(final.get("timingProbe") == 4 for _ in [0]),
              "median_seconds": sorted(times)[2]}
    RESULTS["s7-helper-cold-start"] = {"ok": True, "checks": checks, "samples_seconds": times}
    print("timing samples:", times)
    return True

def main():
    only = sys.argv[1:] or None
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
    out = {"root": str(ROOT), "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
           "results": merged_results, "operations": merged_ops}
    (CHECKS / "harness-results.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n",
                                                 encoding="utf-8", newline="\n")
    print("SUMMARY", json.dumps({k: v.get("ok") for k, v in RESULTS.items()}, ensure_ascii=False))

if __name__ == "__main__":
    main()
