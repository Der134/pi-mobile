#!/usr/bin/env bash
set -eu
packet='/mnt/f/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R5/benchmark-platform'
input='/mnt/f/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R4/archives'
task_root=$(mktemp -d /tmp/pipocket-C1-R5-bench.XXXXXXXX)
printf '%s\n' "$task_root" > "$packet/LINUX-TEMP-ROOT.txt"
printf '%s  %s\n' '1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3' "$input/pi-official.tgz" 'fd8e59d5a511510f6a298afb548f18c7d2b1be404d8b4a27d94fbe49f56cb2d6' "$input/node-v24.21.0-linux-x64.tar.xz" | sha256sum --check > "$packet/linux-input-hash.txt"
tar -xf "$input/pi-official.tgz" -C "$task_root"
tar -xf "$input/node-v24.21.0-linux-x64.tar.xz" -C "$task_root"
export PATH="$task_root/node-v24.21.0-linux-x64/bin:$PATH"
export TMPDIR="$task_root/run-tmp"
export npm_config_cache="$task_root/npm-cache"
mkdir "$TMPDIR"
unset ROUNDS ROUND_MS COUNT NODE_OPTIONS
cd "$task_root/pi-f9a26365568127461c47a07a37dcb42c140a3ac5"
node -p 'JSON.stringify({version:process.version,platform:process.platform,arch:process.arch,versions:process.versions,cpu:require("node:os").cpus()[0],cpus:require("node:os").cpus().length,memory:require("node:os").totalmem(),release:require("node:os").release()})' > "$packet/linux-machine.json"
uname -a > "$packet/linux-uname.txt"
npm --version > "$packet/linux-npm-version.txt"
date -u +%FT%TZ > "$packet/linux-install-start.txt"
set +e
npm ci --workspace packages/schema --include-workspace-root --ignore-scripts --no-audit --no-fund --fetch-retries=0 --fetch-timeout=20000 > "$packet/linux-npm-ci.stdout" 2> "$packet/linux-npm-ci.stderr"
install_exit=$?
set -e
printf '%s\n' "$install_exit" > "$packet/linux-npm-ci.exit"
date -u +%FT%TZ > "$packet/linux-install-end.txt"
if [ "$install_exit" -ne 0 ]; then exit "$install_exit"; fi
cd packages/schema
date -u +%FT%TZ > "$packet/linux-benchmark-start.txt"
set +e
/usr/bin/time -v -o "$packet/linux-resource.txt" /usr/bin/timeout --signal=TERM --kill-after=5s 900s npm run bench -- --out "$packet/linux-official-result.json" > "$packet/linux-official-benchmark.stdout" 2> "$packet/linux-official-benchmark.stderr"
bench_exit=$?
set -e
printf '%s\n' "$bench_exit" > "$packet/linux-official-benchmark.exit"
date -u +%FT%TZ > "$packet/linux-benchmark-end.txt"
mkdir "$packet/linux-intermediates"
find "$TMPDIR" -maxdepth 1 -type f -name '*.json' -exec cp '{}' "$packet/linux-intermediates/" ';'
exit "$bench_exit"
