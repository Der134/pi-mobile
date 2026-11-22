# DS2 交付索引

> **任务**：固定 pi-lens 4.4.8 在 Android 的安装/升级/恢复/路由/许可闭包（派发 `DS2-lens.md` 11 步）
> **状态**：代码+测试+脚本+许可+证据已交；**13 工具真机与平板实测归 DS6**（DS2 零设备操作）
> **基线**：C3-R4 `candidate-source.zip` `9cba3213…5da2c` ｜ 未完候选 overlay `0b77e0e4…cfc5301`（12/12 成员核验）

## 先读哪几份

| 文件 | 用途 |
|---|---|
| [REPORT.md](REPORT.md) | 完整结论、修复、证据、开放项（FACT/INFERENCE/UNKNOWN 标注） |
| [INTERFACE-DS5.json](INTERFACE-DS5.json) | DS5 合入/重打 asset 的精确接口与哈希（含 route 补丁基线/结果哈希） |
| [OPEN-ITEMS.json](OPEN-ITEMS.json) | 7 个开放项（设备实测、性能、模糊多备份、许可排除项等） |
| [CHANGED_FILES.json](CHANGED_FILES.json) | 相对 C3-R4 的变更文件与 overlay 后像哈希 |
| [checks/patch-verify.json](checks/patch-verify.json) | 三份补丁 apply check/apply + 后像逐字节核验 |
| [licenses/NOTICE.md](licenses/NOTICE.md) | 分发包第三方许可清单（附全部原文与归档哈希） |
| [ds6/README.md](ds6/README.md) | DS6 实测运行手册（安全门/13 工具/fresh 7 项/资产/清理） |
| [INPUTS.json](INPUTS.json) | 本轮实际读取并复核的输入哈希（path hash 不等于验收） |
| [OPERATIONS.jsonl](OPERATIONS.jsonl) | 命令/工作目录/退出码/日志（重建自本轮记录与日志 mtime） |

## 补丁（先 check 再 apply，保留行尾）

1. `patches/product-vs-c3r4.patch` —— 5 个 app/lib 文件 + pubspec.yaml/lock；**apply --check=0 / apply=0 / 7 个后像逐字节一致**。
2. `patches/tests-vs-c3r4.patch` —— 3 个测试文件（4 启动专项、真实资产事务、Linux 恢复探针）；同上核验。
3. `patches/route-vs-asset14-pi.patch` —— 对 **schema14 pi.tgz 解包后的** `pi-apk/dist/core/package-manager.js`
   （基线 `09d95257…2d` → 结果 `1e3f5dd4…976`）。DS5 必须把结果文件真实重打进 pi.tgz，不能只改 manifest。

## 产品增量（相对 overlay v2 的唯一源码修复）

- `app/lib/lens_assets.dart`：新增 `_removeStale(support)`，在托管树**校验通过后**回收本资产名下的 `-old-`/`-staging-`
  残留（崩溃后不回收会累计，最终把"缺失恢复"毒化成永久 `旧资产恢复状态不明`）。
- 红例/绿例与 18 项断言：`checks/recovery-red.log` / `checks/recovery-green.log`。

## 关键数字（全部可回源）

- lens 包：**1678 文件 / 13,596,385 B**（解包 68,185,168 B）sha256 `de3ce946…a563`；manifest 240,481 B / `7ce8cf6a…d485c`；native 51,954,736 B / `ea4964fa…5def`
- WSL x86_64 warm ensure（52MB native + 13.6MB tgz + 1678 文件）**≈1.94 s/次**（每次引擎启动与一次性 CLI 前）
- resolver 15/15 ｜ 启动专项 4/4 ｜ Linux 资产事务 8/8 FACT ｜ 恢复探针 18/18 PASS ｜ npm 17 包 integrity 全匹配
- `dart analyze`：**No issues found**（修复前后各一次）
