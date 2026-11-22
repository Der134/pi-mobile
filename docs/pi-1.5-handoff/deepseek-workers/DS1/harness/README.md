# DS1 harness（复跑用工具，不是产品代码）

来源：本 worker 在系统 TEMP 下运行的受控并发夹具；原样交付以便 DS5/DS6 在最终候选上复跑。
所有路径以命令行参数/环境变量传入（脚本顶部常量），不写死交付机的 TEMP。

前置：
- Windows + Node（`node.exe`）+ 已解包的 pi 1.5.0 资产（`pi-apk/dist/bundle/cli.js` 与
  `pi-apk/node_modules/proper-lockfile`）。
- runtime/npm/node_modules/pi-powerline-footer/index.ts：未改基线（C4-R1 后像 006a9b6d…）与
  打过 `product-powerline-common-writer.patch` 的版本（ffb03250…）各一份；runtime-patched 为后者。
- case 目录结构与环境绑定见 orchestrate.py 顶部常量（ROOT/H/DART/NODE/CLI/SM）。

命令：
`@
python -X utf8 harness/orchestrate.py red three-pl-app-pi app-vs-pi app-read-under-lock seq two-app lock-timeout stale corrupt write-failure blocked protocol project timing
`@

说明：`red` 使用基线 App 源码（harness/app/baseline_src）+ 未改 powerline；其余场景使用
`harness/app/src_patched`（= 产品补丁后的 config_store.dart/settings_file_lock.dart）与 runtime-patched。
本目录只用于取证/复跑，不属于 App 构建输入。
