# 补丁说明

- product.patch：无。本轮未改任何产品源码。
- tests.patch：无。宿主判据在交付 tools/host-pipeline/ 外部运行，未写入共享测试树。
- DS3-device-lifecycle-additions.patch：对已封存 DS3 direct 脚本树（37aeed0d…）的 add-only 补丁，新增 tools/ds3r1/lifecycle_extra.py 与 tools/ds3r1/cli_lifecycle.py。验证：git -c core.autocrlf=false apply --check → apply 于新拷贝的 SEALED-DIRECT；两份后像 sha256 相符；应用后 sealed negatives 仍 37/37（checks/device-script-additions.json）。设备未执行（UNKNOWN，交 DS6）。
