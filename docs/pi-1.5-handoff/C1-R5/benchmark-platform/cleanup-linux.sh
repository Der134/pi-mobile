#!/usr/bin/env bash
set -eu
target='/tmp/pipocket-C1-R5-bench.zUFn2h74'
packet='/mnt/f/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R5/benchmark-platform'
canonical=$(readlink -f "$target")
test "$canonical" = '/tmp/pipocket-C1-R5-bench.zUFn2h74'
test -d "$canonical"
test ! -L "$target"
rm -rf -- "$canonical"
test ! -e "$target"
printf '%s\n' '{"root":"/tmp/pipocket-C1-R5-bench.zUFn2h74","canonicalChecked":true,"removed":true,"exists":false,"exit":0,"oldDeniedRootsTouched":false}' > "$packet/LINUX-CLEANUP.json"
