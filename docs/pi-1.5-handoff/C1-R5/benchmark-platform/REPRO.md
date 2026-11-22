# 固定官方 benchmark 复跑

**FACT**：本轮实际入口是固定 commit `f9a26365568127461c47a07a37dcb42c140a3ac5` 的 `packages/schema/package.json:31` → `node --expose-gc test/bench/all.ts`。它顺序运行 conformance、speed、speedNoEval、setup、memory、size 六段；设置子进程 `ATA_NO_NATIVE=1`。来源：本包 upstream 快照与原始命令。

## 在新系统临时目录执行

```sh
# 在实际 Linux x64；以下每次使用新的 task，不覆盖本交付文件。
# source_archive = C1-R4/archives/pi-official.tgz
# node_archive = C1-R4/archives/node-v24.21.0-linux-x64.tar.xz
task=$(mktemp -d /tmp/pipocket-C1-R5-bench-replay.XXXXXXXX)
tar -xf "$source_archive" -C "$task"
tar -xf "$node_archive" -C "$task"
export PATH="$task/node-v24.21.0-linux-x64/bin:$PATH"
export TMPDIR="$task/run-tmp"
export npm_config_cache="$task/npm-cache"
mkdir "$TMPDIR"
unset ROUNDS ROUND_MS COUNT NODE_OPTIONS
cd "$task/pi-f9a26365568127461c47a07a37dcb42c140a3ac5"
npm ci --workspace packages/schema --include-workspace-root --ignore-scripts --no-audit --no-fund --fetch-retries=0 --fetch-timeout=20000
cd packages/schema
/usr/bin/time -v -o "$task/resource.txt" /usr/bin/timeout --signal=TERM --kill-after=5s 900s npm run bench -- --out "$task/results.json" > "$task/stdout" 2> "$task/stderr"
```

**FACT**：执行前校验源码归档 SHA256 `1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3`、Node 归档 `fd8e59d5a511510f6a298afb548f18c7d2b1be404d8b4a27d94fbe49f56cb2d6`、原锁 `802adbf0a5e093830226723f37b8971ce42eee442181a1471e0b70b1396b244a`。完整传递版本/来源/integrity 见 `linux-dependency-install.json`、原 `upstream/package-lock.json`；安装来源为原锁列出的精确 registry tarball，不是 App 运行时依赖。

**FACT**：本轮 Linux 实际执行脚本、命令时间、完整 stdout/stderr、exit、resource 和 JSON 已单列本目录；`run-linux-benchmark.sh` 是该次原样执行记录，包含本次输出路径，不能直接重跑覆盖本交付。默认 speed 15 轮、每次校准目标 30ms；setup 使用 1000 个 corpus schema，memory 3200 个，分别由官方入口原代码设置。若更改这些值，必须记录并作为不同工作量样本。

**INFERENCE**：完整 JSON 加退出 0 仅能证明该固定机器/依赖/工作量下比较入口完成；规范不符合的案例仍按 actual/expected 记录。比较器和样本来自固定上游，不能由当前一次运行推断全局复杂度、所有平台速度或 App 页面性能。

**UNKNOWN**：真实 ARM32/macOS 的产品平台条件仍缺；按 `PLATFORM-TASKS.md` 交真实执行者，不能用上述 Linux x64 benchmark 替代。归档复核后仅删除本轮新建 task，旧审批拒绝目录不触碰。
