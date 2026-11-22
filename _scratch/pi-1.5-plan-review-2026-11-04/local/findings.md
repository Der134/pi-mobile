# 独立核查：pi 1.5 升级计划对本地仓库与桌面环境的事实断言

- 核查人：local-verifier（task-2，独立上下文，只读）
- 核查时间：2026-11-04，Asia/Singapore
- 工作目录：F:\workspace\pi-mobile；沙箱 danger-full-access；未修改 docs/、pipocket/、C:\Users\12648\.pi；未安装/升级/删除任何 npm 包；未构建；未碰设备；未发起模型调用；唯一写入 = 本目录。
- 基线：根仓库 HEAD **69ec483749f2139a548b6e2de4df968ca04e81b9**；pipocket HEAD **7182ed947b97aba909dd39858d0ac0455b53262f**（与 audit §2 记录一致）。根工作树有既有 _scratch 修改；pipocket 有既有未跟踪 verification/*（本轮未动）。
- 被核查文档：计划 docs/pi-1.5-upgrade-worker-plan-2026-11-04.md（127 行，sha256 EFFC70E70B91C9A87701406E3DC51E59EAA98054161357FC5C85944FB6AF7FF9）；W0 审计 docs/pi-1.3-to-1.5-audit-2026-11-04.md（720 行）；独立审查 docs/pi-1.3-to-1.5-audit-review-2026-11-04.md（172 行）。

---

## 0. 结论速览（详见各节证据）

| # | 级别 | 结论 |
|---|---|---|
| C1 | P1 | 计划 §二 的 W0 已被现有 720 行 audit 实质完成；计划全文 **0 处**引用该 audit/审查（grep 计数 0），按计划会重做并可能与 audit 冲突/重复。且 audit 当前 sha256 与审查文档声明值**逐字节相同** ⇒ R1–R4 四项补正**尚未落盘**。 |
| C2 | P1 | 计划 §一 line 11 的 UNKNOWN 已部分过时：桌面已装扩展清单/版本、npm 最新版本、1.3.0→1.5.0 全量变更矩阵**都已有现成证据**；真正仍 UNKNOWN 的只剩「运行时兼容性 / 设备当前版本 / 移动端逐包可用性」。 |
| C3 | P1 | 计划称「用户已明确请求接入解析器」「用户已要求文档解析」（line 35、69），在 TODO/CHANGELOG/DECISIONS/pipocket/issues 中**无任何记录**（grep 见 §6）；现存最接近证据是 ISSUE-086:54「移动端确实缺网页/PDF 抓取，待评」。无来源则不能写成 FACT。 |
| C4 | P2 | 计划 line 8 的 file:line 引用不精确：attach.dart:78 只是 PDF 分支；Office/压缩包拒绝在 :81-84。archive 也不是「仅声明」——产品代码 2 处真实使用（引擎 tgz 解包、会话 ZIP 导出）。 |
| C5 | P2 | 计划 W1 输入缺可直接核对的路径：桌面 pi home = C:\Users\12648\.pi\agent（settings.json:2-9 + npm/package.json:4-11 + node_modules 六个包版本）；移动端 pi home = App 私有 support/pihome，且 App 内已能执行 pi install npm:*（内置 npm）。 |
| C6 | P2 | 计划 W3 写「项目原有资产打包脚本」，但 pipocket/tools/ 无打包脚本；实际脚本只在 _scratch/pi130-2026-10-20/tools/（assemble.mjs、closure.mjs、smoke130.mjs）与 _scratch/pi-subagents-stage1-2026-10-11/tools/repack_pi_asset.mjs。 |
| C7 | P2 | 计划验收门槛的 dart / flutter **不在 PATH**；run-logic-tests.ps1 硬编码 F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe（存在）；镜像目录/keystore/releases/issues/progress.md 均存在。 |
| C8 | P2 | 桌面版本证据链有坑：F:\Pi\package.json 声明 ^1.1.0、package-lock.json 与 node_modules/.package-lock.json 仍钉 1.1.0，但 node_modules/@earendil-works/pi-coding-agent/package.json 实为 1.5.0（mtime 2026-11-04 10:24）。只看 lockfile 会得出错误结论。 |
| C9 | P2 | 移动端并非「只认 skill/prompt / 只认显式 --extension」：App 设置页暴露 packages 且内置 npm，pi install npm:* 可用（ISSUE-086、CHANGELOG v1.2.38 真机装过 npm:pi-subagents）；计划 W1/W4 未利用/未覆盖这条通道。 |

---

## 1. 计划 §一 FACT 逐条核对

### 1.1 pipocket/app/assets/engine/engine_manifest.json:1

命令：

    Get-Content -LiteralPath 'pipocket/app/assets/engine/engine_manifest.json' | ForEach-Object -Begin {$i=0} -Process {$i++; "{0}: {1}" -f $i,$_}

输出：

    1: {"assetVersion": 12, "piVersion": "1.3.0"}

- **FACT**：manifest 现值 = assetVersion **12** / piVersion **1.3.0**，与计划 line 7 一致（43 B）。
- **FACT**：与 CHANGELOG 2026-11-04 发布闸门（v1.4.4/253、引擎 pi 1.3.0）口径一致（CHANGELOG.md:3-10、TODO.md:27）。

### 1.2 pipocket/app/pubspec.yaml:19

    $p=Get-Content -LiteralPath 'pipocket/app/pubspec.yaml'; $p[18]
    19: version: 1.4.4+253

- **FACT**：pubspec 版本 = 1.4.4+253，与计划 line 7 一致。

### 1.3 pipocket/app/lib/attach.dart:7,78（PDF/Office 拒绝的实际行与语义）

行号输出（attach.dart 1-100 行逐行读取）：

- :7 内容为「- **PDF/Office/压缩包明确拒绝**（pi 无解析器，假装支持比不支持更糟）；」（文件头能力边界注释）
- :62 函数签名 String? validateAttachment(String mime, String name, int size)
- :78 if (lower.endsWith('.pdf')) {
- :79 return 'pi 无法解析 PDF（无解析器）。请转成文本/Markdown 再发。';
- :81-83（Office/压缩包）if (RegExp(r'\.(docx?|xlsx?|pptx?|zip|rar|7z|tar|gz)$', ...)) { return 'pi 无法解析 Office 文档与压缩包。请导出为文本/图片格式再发。'; }

- **FACT**：语义正确——这是**发送/附件入对话**路径（validateAttachment 后由 composePrompt 组装），明确拒绝 PDF/Office/压缩包，不是预览路径。
- **FACT（引用精度问题）**：:78 只覆盖 **PDF** 分支；**Office/压缩包拒绝在 :81-84**。计划 line 8 把它们合并记为 :7,78，属行号引用不精确（P2）。正确写法：attach.dart:7,78-84（或 :62-86 整个函数）。

### 1.4 archive 依赖：是声明还是实际使用？

    Select-String -LiteralPath 'pipocket/app/pubspec.yaml' -Pattern 'archive'
    38:   archive: ^4.3.0

全仓 package:archive 命中（Get-ChildItem -Recurse 后 Select-String 'package:archive'）：

    F:\workspace\pi-mobile\pipocket\app\lib\ui\sessions_page.dart:7: import 'package:archive/archive.dart';
    F:\workspace\pi-mobile\pipocket\app\lib\engine_asset_transaction.dart:4: import 'package:archive/archive.dart';
    F:\workspace\pi-mobile\pipocket\app\test\logic\npm_asset_contract_test.dart:18: import 'package:archive/archive.dart';
    F:\workspace\pi-mobile\pipocket\tools\check-engine-npm-tgz.dart:16: import 'package:archive/archive.dart';

实际调用：

- engine_asset_transaction.dart:64：final archive = TarDecoder().decodeBytes(GZipDecoder().decodeBytes(tgz)); → **引擎资产安装（pi.tgz 解包）依赖它**。
- ui/sessions_page.dart:552-561：final archive = Archive(); ... ZipEncoder().encodeBytes(archive) → **会话 ZIP 批量导出依赖它**。
- pubspec.lock:4-11 记录 archive 4.3.0 / direct main / sha256 6c5bcd986e06b94e3c40244af471750840a3d2341d1f9763a1100a14add517b4。

- **FACT**：archive 不是「仅声明」：产品代码 2 处 + 测试 + 工具共 4 个文件真实使用。
- **FACT**：计划 line 8 只说「pubspec.yaml 已有 archive 依赖」，字面为真，但**遗漏了它已在用的位置**；对 W2/W5 有直接价值：archive 4.3.0 能解 ZIP，而 DOCX/XLSX/PPTX 就是 ZIP+XML 容器（见 §7 建议）。
- **INFERENCE**：若 W2 选「应用内自解析 OOXML」路线，可复用现成 archive 解 ZIP，但仍需新增 XML 解析依赖（当前 pubspec 无 xml 类库；见 §1.5）；反证条件 = W2 选择成熟第三方 Office 库或 PDF 渲染库。

### 1.5 当前 pubspec 依赖面（文档阅读能力是否存在）

pubspec.yaml:30-38 依赖仅：flutter、cupertino_icons ^1.0.8、path_provider ^2.1.5、flutter_mermaid ^0.1.0、shared_preferences ^2.5.5、archive ^4.3.0。

- **FACT**：当前**没有任何 PDF / Office / 文档解析/渲染依赖**；计划 line 12「首期本地只读预览 PDF/DOCX/XLSX/PPTX」必然是净新增依赖（W2/W5 范围）。
- **FACT**：计划 line 10 引用的 packages 文档内容属实（下节）。

### 1.6 计划 §一 其余 FACT（官方文档类）

- **FACT**：固定提交 v1.5.0（f9a26365568127461c47a07a37dcb42c140a3ac5）docs/packages.md:3-5：「A package is an ordinary directory or npm package. It can expose conventional resource directories, declare explicit paths under the pi key in package.json, and carry its own runtime dependencies.」——计划 line 10 的表述一致。
- **FACT**：同文件 :25-31：pi -e npm:@example/pi-tools 可用，-e/--extension 包缓存到 ~/.pi/agent/tmp/extensions/；:37-44 来源表（npm/git/URL/local）。**这直接关系到移动端 --extension 的语义**（见 §4）。
- **FACT**：v1.3.0 的 docs/packages.md 与 cli.md 已存在同样的 package/-e 说明（提交 71023aec1546d6d677a65669c5665c0927ce0dd0：cli.md:189/194、packages.md:23-25）⇒ package 机制不是 1.5.0 新增，移动端 1.3.0 资产同样具备该能力面。
- **UNKNOWN（本轮未覆盖）**：计划 line 9 的 release notes 逐项内容、line 10 的 RPC JSONL 描述属外部上游材料；本轮只核本地/桌面事实，未重复 audit 已做的 release 全文核验（audit §9 尾部 lines 673-677 已记 1.4.0/1.5.0 发布正文哈希与逐项核对）。判据：见 audit §8/§9，或重取 GitHub release 正文。

---

## 2. 计划 W0 是否已被现有 audit 完成

### 2.1 SHA-256 比对（R1–R4 是否已落盘）

> **时效更正（2026-11-04 17:32）**：本节的「R1–R4 尚未落盘」只对 93C0565E…（720 行）版本成立；该文件随后被另一并发进程修订。当前版本与时间线见文末「补充：audit 并发修订追踪（时效更正）」；计划若派发 W0/W4，必须绑定明确 hash。

    Get-FileHash -Algorithm SHA256 -LiteralPath 'docs/pi-1.3-to-1.5-audit-2026-11-04.md'
    Hash : 93C0565EEB638F06BEB011E15C56B6A45C7FDC0A1342DC0466E0A433A3EA7E80

审查文档 docs/pi-1.3-to-1.5-audit-review-2026-11-04.md:5：

> **FACT**：本次所审文件的 SHA-256 为 93c0565eeb638f06beb011e15c56b6a45c7fdc0a1342dc0466e0a433a3ea7e80。

- **FACT**：当前 audit 与审查所审版本**逐字节相同**（哈希一致，仅大小写差异）。
- **INFERENCE**：R1–R4 四项补正意见**尚未写回 audit**（审查 §2 的 R1-R4 全部针对该哈希版本；若已改，哈希必变）。反证条件 = 存在另一份已改副本；当前 docs/ 下只有这一份审计（glob 确认）。
- 影响：计划若按「W0 待做」派工，worker 会重做一份尚未吸收 R1–R4 的新报告；先补正 audit 再让 W4/W6 依赖它更省。

### 2.2 W0 的 4 条任务 / 验收 与 audit 对照

计划 W0 任务（plan:45-49）、验收（plan:49）：

| 计划 W0 要求 | audit 对应证据（file:line + 原文摘要） | 判定 |
|---|---|---|
| 1. 记录两仓库 HEAD、状态、引擎 manifest、Node 和 app 版本来源；逐条查看 TODO 2026-11-04 最新项 | audit §2 :17（两 HEAD + 状态限制）、:19-26 对象表（manifest assetVersion=12/piVersion=1.3.0；pubspec 1.4.4+253；Node 显示 26.4.0；引擎版本探测 engine_service.dart:1630；Node 最低 >=22.19.0）、:32-41 TODO 逐条表（TODO.md:11,13,15,16,17,18,20,49-61）；本轮复核 TODO 当前 2026-11-04 条目就在 :9-20，历史 R04/R05 在 :49-61，行号对得上 | **已完成** |
| 2. 固定 1.3.0/1.5.0 标签与提交；按包逐版遍历 changelog/release；覆盖中间补丁；不可读标 UNKNOWN | audit §1 :7「正式版本是 1.4.0、1.5.0，没有 1.3.x/1.4.x 中间补丁；pi-schema 首发 1.5.0」；§8 :174-181 三标签提交（1.3.0 71023aec…、1.4.0 4a08025…、1.5.0 f9a2636…）；:182-201 六包 npm 版本/integrity 锁；§9 尾部 :668-677 历史标签与 release 全文哈希核对；§3 :47-51 覆盖办法 | **已完成** |
| 3. 按 RPC、会话/压缩、模型/供应商、MCP/codemode、扩展、配置、资源、流式/UI、终端 分类；每项标现有/需适配/仅引擎继承/不可达/待验证 | audit §4 :57-70 11 个影响族（S/R/H/M/U/C/E/F/I/V/T/O），状态列含 待验证/现有/仅引擎继承/需适配/不可达不适用；§9 矩阵每行「族/本地入口/状态/探针」 | **已完成**（但 R1/R2/R4 指出其中 4 处分类/探针需补正，见审查 §2） |
| 4. 输出 P0/P1/P2、依赖图、可重复行为探针；特别列 schema 强转、错误格式、旧会话兼容、扩展 UI、图片、中止 | audit §5 :80-93（P0/P1/P2 定义 + mermaid 依赖图）、§5 :95-109 W3/W4 最小清单；§6 :111-159 探针 P-R/P-S/P-S2/P-E/P-X/P-H/P-H2/P-A/P-I/P-M/P-U/P-C/P-F/P-T/P-O，含固定输入与断言（P-S 即 schema 强转/错误格式；P-H 旧会话；P-E 扩展 UI；P-I 图片；P-A 中止） | **已完成（规格层）** |
| 验收：矩阵覆盖所有已获取版本变更；每项可追溯原文和本地实现；给 W3/W4 最小清单无需猜测 | audit §10 :682 原始输出 CHECK_OK matrix=377 unique=377 sections=11 fixed_source_paths=42 worktree_status_unchanged_excluding_report=true；本轮独立复核矩阵行数 = **377**；§8 命令快照 :203-221 | **已完成（静态证据层）** |

补充 FACT：audit 共 14 个三连标题小节（11 个包章节 + 历史标签/release/其他小节），矩阵 ID 形如 coding-agent-001 … telemetry-012；本轮 Select-String 计数 = **377**。

- **FACT**：计划正文对上述两份现存文档的引用数 = **0**：

      (Select-String -LiteralPath 'docs/pi-1.5-upgrade-worker-plan-2026-11-04.md' -Pattern 'audit|审计报告|独立审查|pi-1.3-to-1.5').Count
      0

- **INFERENCE**：计划把已完成的 W0 重新列为「阶段 0 / W0 基线、上游逐版清单」（plan:19、41-50），会让 worker 重做 720 行/377 行矩阵；且没有要求先吸收 R1–R4，W4/W6 若以旧 audit 为输入会继承审查已指出的 4 个 P2 问题。反证条件 = 用户/Lead 已知此重复并故意重做（例如要全新独立报告）——未见任何文档说明。

---

## 3. 桌面环境事实（W1 的 UNKNOWN 是否已可解）

### 3.1 桌面 pi 实际版本

- Get-Command pi → Name: pi.ps1 / Source: F:\Pi\pi.ps1（PATH 上唯一 pi）。
- F:\Pi\pi.ps1（全文）调用 "$basedir/node_modules/@earendil-works/pi-coding-agent/dist/bundle/cli.js"；Test-Path ...dist\bundle\cli.js = True。
- F:\Pi\node_modules\@earendil-works\pi-coding-agent\package.json：
  - :2 "name": "@earendil-works/pi-coding-agent"
  - :3 "version": "1.5.0"
  - 文件 mtime = 2026-11-04 10:24:27；F:\Pi\pi.ps1/.cmd/pi mtime = 2026-11-04 10:24:35。

- **FACT**：**桌面实际运行的 pi = 1.5.0**（版本文件 + 启动器指向 + mtime 一致）。
- **FACT（坑）**：F:\Pi\package.json:3 仍是 "@earendil-works/pi-coding-agent": "^1.1.0"；F:\Pi\package-lock.json:443-445 仍解析 pi-coding-agent-1.1.0.tgz；F:\Pi\node_modules\.package-lock.json 内六个 @earendil-works/* 也仍是 1.1.0。
- **INFERENCE**：lockfile 是旧安装（2026-10-13）残留，之后 pi 被自更新/覆盖到 1.5.0（node_modules 与启动器 2026-11-04 更新）但未重跑 npm install。任何 worker 若用 package-lock.json、npm ls 或隐藏 lock 判断版本，会得到**错误**的 1.1.0。反证条件 = 找到 2026-11-04 之后重新生成 lock 的记录/文件。
- **FACT**：桌面配置 C:\Users\12648\.pi\agent\settings.json:10 "lastChangelogVersion": "1.5.0" —— 佐证 pi 1.5.0 已首启。

### 3.2 已安装扩展清单（桌面 user scope）——可直接写进 W1 输入

C:\Users\12648\.pi\agent\settings.json:2-9：

    "packages": [
      "npm:pi-web-access",
      "npm:@juicesharp/rpiv-ask-user-question",
      "npm:@juicesharp/rpiv-todo",
      "npm:pi-lens",
      "npm:pi-powerline-footer",
      "npm:pi-subagents"
    ],

C:\Users\12648\.pi\agent\npm\package.json:4-11（npm 安装根清单，版本范围）：

    "dependencies": {
      "@juicesharp/rpiv-ask-user-question": "^2.15.0",
      "@juicesharp/rpiv-todo": "^2.15.0",
      "pi-lens": "^4.4.8",
      "pi-powerline-footer": "^0.22.0",
      "pi-subagents": "^0.84.0",
      "pi-web-access": "^0.46.0"
    }

实际安装版本（读 C:\Users\12648\.pi\agent\npm\node_modules\ 下各包 package.json 的 name+version，非 npm ls）：

| 包 | 已装版本 | 来源/作用域 | 安装路径 |
|---|---|---|---|
| pi-web-access | **0.46.0** | npm:, user | C:\Users\12648\.pi\agent\npm\node_modules\pi-web-access |
| @juicesharp/rpiv-ask-user-question | **2.15.0** | npm:, user | ...\node_modules\@juicesharp\rpiv-ask-user-question |
| @juicesharp/rpiv-todo | **2.15.0** | npm:, user | ...\node_modules\@juicesharp\rpiv-todo |
| pi-lens | **4.4.8** | npm:, user | ...\node_modules\pi-lens |
| pi-powerline-footer | **0.22.0** | npm:, user | ...\node_modules\pi-powerline-footer |
| pi-subagents | **0.84.0** | npm:, user | ...\node_modules\pi-subagents |
| （传递依赖）@juicesharp/rpiv-config | 见 node_modules | 依赖 | ...\node_modules\@juicesharp\rpiv-config |

- **FACT**：settings.json:20-25 extensionChangelogVersions 只记录 4 个包：pi-web-access 0.46.0、pi-lens 4.4.8、pi-powerline-footer 0.22.0、pi-subagents 0.84.0；两个 @juicesharp 包无记录（原因本轮未查，UNKNOWN：可能是其 package.json 无 pi.changelogPath/CHANGELOG.md，或首启未触发）。不影响「已装清单」结论。
- **FACT**：各包 peerDependencies 里对 pi 的约束：pi-web-access / pi-lens / rpiv-* 多数为 "@earendil-works/pi-coding-agent": "*"；pi-powerline-footer 为 >=0.81.0；pi-subagents 为 "@earendil-works/pi-ai": ">=1.2.0"。⇒ 从声明的 semver 看，1.5.0 满足六个包的 peer 要求（这**不是**运行时兼容证明）。
- **FACT**：npm 官方 registry 查询（Invoke-RestMethod https://registry.npmjs.org/ 各包）结果：六个包 **latest 全部等于已装版本**，license 均 MIT：

      pi-web-access => latest=0.46.0 license=MIT
      @juicesharp/rpiv-ask-user-question => latest=2.15.0 license=MIT
      @juicesharp/rpiv-todo => latest=2.15.0 license=MIT
      pi-lens => latest=4.4.8 license=MIT
      pi-powerline-footer => latest=0.22.0 license=MIT
      pi-subagents => latest=0.84.0 license=MIT

- **FACT**：计划 line 11 把「实际已安装扩展清单、每个扩展最新版本」列为 UNKNOWN —— 现已可核对，**该 UNKNOWN 不成立**（清单与最新版本均可直接读文件/查 registry）。仍 UNKNOWN 的是：**这些扩展在 pi 1.5.0 桌面/Android 上的运行时兼容性**（需实跑，见 W1 原验收 line 60）。
- **FACT**：计划 line 11 的「1.3.0 到 1.5.0 全量变更……尚未完成核对」也不成立：audit 377 项矩阵 + §8 版本锁已完成。
- **UNKNOWN（仍成立）**：「设备当前版本」——本轮不操作设备。现有文档快照：TODO.md:27-29（平板 2026-10-29 已装 1.4.4/253；手机仍 1.4.3/252，2026-10-28 时点）、CHANGELOG.md:8（2026-11-04 正式包在新建 API36 phone AVD 首次资产安装/启停冒烟，未覆盖正式平板数据）。判据：需要设备 dumpsys package / pm path 回拉，或用户确认——现有文档只能给「快照」，不能当「当前」。
- **FACT（W1 可立即使用的额外线索）**：六个包的 pi 清单（package.json 的 pi 键，本轮逐包读取）：
  - pi-web-access: {"extensions":["./dist"]}
  - rpiv-ask-user-question: {"extensions":["./index.ts"]}
  - rpiv-todo: {"extensions":["./index.ts"]}
  - pi-lens: {"extensions":["./dist/index.js"],"skills":["./skills"]}
  - pi-powerline-footer: {"extensions":["./index.ts"]}
  - pi-subagents: {"extensions":["./bundle/index.js"],"skills":["./skills"],"prompts":["./prompts"]}

---

## 4. 移动端扩展可达性（App 内能否安装/加载 npm 扩展；六个桌面扩展在移动端的命运）

### 4.1 App 的引擎 home 与扩展注入

- pipocket/app/lib/engine_service.dart:644 计算 home（= support.path + "/pihome"）；:679-686 的 LaunchSpec env 里以 'PI_CODING_AGENT_DIR': home、HOME: support.path、PATH 注入 nodeShim 等传给引擎。
- :664-672（原样摘录，无插值）：

      final extra = await _prepare(attempt, _readEngineArgs(support.path));
      final extraArgs = <String>[
        ...?((extra['args'] as List?)?.map((e) => e.toString())),
        for (final e in ((extra['namedArgs'] as Map?) ?? const {}).entries)
          ...[e.key.toString(), e.value.toString()],
        for (final e in ((extra['extensions'] as List?) ?? const [])
            .map((e) => e.toString()))
          if (e.trim().isNotEmpty) ...['--extension', e.trim()],
      ];

- pipocket/app/lib/settings_manager.dart:148-167：engineExtensions() / setEngineExtensions() 读写 supportDir/engine_args.json 的 extensions 列表；注释「显式扩展文件路径列表 → 启动时拼成多组 --extension <path>」。
- **FACT**：移动端引擎的 pi home = **App 私有 support/pihome**，不是 C:\Users\12648\.pi；因此桌面 settings.json 的 6 个 packages **默认一个都不会被移动端加载**（不同 home，无共享路径）。
- **FACT**：--extension 的值是**原样字符串**注入；按 1.5.0 官方 docs/packages.md:25-31，-e npm:<pkg> 合法（缓存在 ~/.pi/agent/tmp/extensions/）。故从机制上说，App 也可通过 --extension 传 npm 裸 spec（但 App UI 的提示与默认用法是本地文件路径：settings_page.dart:1003-1004）。

### 4.2 App 内安装 npm 扩展包：可以

- pipocket/app/lib/engine_setup.dart:58-63：

      /// O8（ISSUE-064 C1 的出路）：随 APK 下发的内置 npm。
      static const _npmTgzAsset = 'assets/engine/npm.tgz';

  :214-223 extractNpm() 校验 pi/npm 资产组；assets/engine/ 目录实有 npm.tgz（3,389,735 B）与 pi.tgz（14,712,812 B）（本轮 Get-ChildItem 实测）。
- engine_service.dart:662 启动前 _injectNpmCommand(nativeDir, home)；:986-1022 把 settings.json 的 npmCommand 写为 [<nativeLibDir>/libnode.so, <support>/npm/bin/npm-cli.js]（注释 O8/ISSUE-064）。
- pipocket/app/lib/settings_page.dart:1105-1109（设置页「扩展与技能」组）：_valueRow('packages（npm/git 包）', 计数表达式, () => _editStringList('packages', 'packages（每行一条）'), sub: 'npm 来源可用（App 内置 npm，需先装好引擎资产，O8）· git 来源仍不可用（引擎沙盒无 git，ISSUE-047/048）')。注：计数表达式在原文件中是 Dart 字符串插值（读 _s['packages'] 长度），此处未逐字转写。
- settings_page.dart:470-554：_cliInstall() 对话框（标题「安装扩展 / 技能包」），hint 'npm:包名 或 ./local/path'（:491），最终 _runCli(['install', target])（:553）；:1017-1019 安全提示明确「npm:（O8）会从 npm 源拉取远端代码」。
- **FACT**：移动端具备「安装/加载 npm 扩展包」的完整链路（内置 npm + packages 设置 + pi install UI + --extension），并非只认 skill/prompt，也不限于本地路径。
- **FACT（已有真机先例）**：CHANGELOG.md:405-428（v1.2.38/227，2026-10-11）：App 内安装 npm:pi-subagents → added 7 packages…、pi list = User packages: npm:pi-subagents、落 pihome/npm/node_modules/pi-subagents、扩展命令 ×21、前台 scout 委派成功（唯一计费 $0.01）；:414-415 记录当时 async:true 报 spawn node EACCES。
- **FACT（后续修复）**：engine_service.dart:556-595 _ensureNodeShim（2026-10-11 探针注释）：为 pi-subagents async 路径 spawn('node', …) 在 PATH 建 node/nodejs 符号链接；:559-562 明写「pi-subagents 的 async 路径…」。
- **FACT**：App 侧对 pi-subagents 有专门集成：chat_page.dart:2163-2165 读写 support/pihome/extensions/subagent/config.json；async_runs.dart 解析 cache 下 pi-subagents-uid-*/async-subagent-runs/；CHANGELOG.md:287-301（2026-10-11 v1.2.47/236）真机验证配置白名单合并写。
- **FACT**：资源页只列 skill/prompt/theme 不代表引擎不加载扩展：resource_catalog.dart:52-54「只认 source == "skill" / "prompt"；其余（extension 等）忽略——那不是本页范围」。
- **FACT**：ISSUE-086（2026-10-09）已做过移动端包选型：pipocket/issues/ISSUE-086.md:20（用户级落点 <agentDir>/npm = pihome/npm；getNpmInstallRoot）、:24（无 git；npm 可用=O8）、:44-57 选型表：
  - pi-mcp-adapter / billion-context / @langfuse / pi-claude-bridge / pi-background-tasks：不装
  - **pi-subagents：不装（D16 ③ 多 agent）** ← 该结论后来被 CHANGELOG v1.2.38 的「真机装 pi-subagents 成功」取代（历史决策已变）
  - **pi-lens：不装（依赖 LSP/linter/formatter 二进制，沙盒不具备）**
  - **pi-powerline-footer：不装（TUI 状态栏，RPC 宿主无意义）**
  - **pi-web-access：待评（移动端确实缺「网页/PDF 抓取」，但要联网+大文件面）**
  - **rpiv-ask-user-question / rpiv-todo：待评**
  证据：ISSUE-086.md:46-57 表格原文（含「待评（不预装）」措辞）、:54 原文「移动端确实缺「网页/PDF 抓取」」。

### 4.3 六个桌面扩展在移动端的真实命运（逐包）

前提：桌面 6 包默认**不加载**（不同 pi home，§4.1）。若用户在移动端 App 内安装同名包，则引擎会加载；是否可用需逐包看依赖：

| 包 | 移动端默认 | 若在移动端安装（INFERENCE + 依据） |
|---|---|---|
| pi-powerline-footer | 不加载 | **无移动端表面**：入口 index.ts 通过 ctx.ui.custom( 渲染状态栏（该文件 :1469），RPC 模式的 custom 由上游返回 undefined/空实现（audit §1:10 已记，源 rpc-mode.ts L228）；ISSUE-086:52 同结论「RPC 宿主无意义」 |
| pi-lens | 不加载 | **原生依赖不可用**：dist 内引用 @ast-grep/napi（7 处命中）；本机已装平台包仅 @ast-grep/napi-win32-x64-msvc / cli-win32-x64-msvc；npm registry（0.51.1）optionalDependencies 列出的平台只有 darwin/linux-gnu/linux-musl/win32，**无 android** ⇒ Android 上没有可加载的 .node；ISSUE-086:50 同结论 |
| pi-subagents | 不加载 | **移动端已有成功先例，但不是此版本**：CHANGELOG v1.2.38 真机装的是当时版本（CHANGELOG:456 明确写 pi-subagents@0.77.0），桌面现为 **0.84.0**，0.84.0 未在 Android 验证；async 需 node shim（已实现，engine_service.dart:556-595） |
| pi-web-access | 不加载 | **可能加载/需联网**：纯 JS 依赖（undici/unpdf/linkedom/turndown 等，见各包 dependencies），但功能是网页/PDF 抓取（网络 + 大文件）；ISSUE-086:54 待评，未在移动端验证 |
| @juicesharp/rpiv-ask-user-question | 不加载 | **待评**：依赖 pi-tui 的 extension UI 交互（19 个文件 import pi-tui），App 的 extension_ui 宿主是否覆盖其用到的 UI 原语需实测；ISSUE-086:55 已列「必须先验证扩展 UI 通道」 |
| @juicesharp/rpiv-todo | 不加载 | **待评**：3 个文件 import pi-tui，偏 TUI live overlay；ISSUE-086:56 记「对 RPC 宿主是否可见 = UNKNOWN」 |

- **FACT**（六包 import 统计，本地扫描，排除 node_modules 内文件）：import @earendil-works/pi-tui 的文件数：pi-web-access 4、rpiv-ask-user-question 19、rpiv-todo 3、pi-lens 4、pi-powerline-footer 10、pi-subagents 28；child_process 命中文件数：pi-web-access 11、rpiv-ask-user-question 1、pi-lens 9、pi-powerline-footer 3、pi-subagents 50。
- **INFERENCE**：因此「桌面六包在移动端全部可用/全部不可用」都不成立——正确说法是「默认都不加载；若在移动端安装，powerline-footer 无 UI 表面、pi-lens 原生依赖缺失、其余需实测」。反证条件：在 Android 上实测安装并拿到运行日志（W1/W4 应给出）。
- **INFERENCE（对计划 W1/W4 的适用范围影响）**：计划 W1 验收 line 60「每个实际发现的包都有状态与证据；不能访问的设备范围清楚」若只盘点桌面 home，会漏掉**移动端 packages 通道**（App 内安装的包在 pihome/settings.json 的 packages，落 pihome/npm）；W4 line 92「在隔离配置加载 W1 的可测试扩展」若在桌面 1.5.0 引擎跑，只能验证「扩展对 1.5.0 引擎 API 的兼容」，**不能推出 Android 可用**（AGENTS §5.3「回源验证」「没有证据不得写 PASS」）。反证条件：W4 明确把「桌面引擎兼容」与「Android 可加载」分两栏验收。

---

## 5. 计划要求 worker 使用的工程命令/路径是否真实存在

逐项 Test-Path / Get-Command（本轮实测）：

| 计划引用的路径/命令 | 计划位置 | 结果 |
|---|---|---|
| pipocket/tools/run-logic-tests.ps1 | W3:82 / W4:94 / W5:105 / W6:115 | **True**（1,100 B；脚本内硬编码 dart 路径，见下） |
| F:\workspace\pipocket-rel-build\app\ | AGENTS/构建纪律（计划间接依赖） | **True**（镜像根含 android/build/.dart_tool/lib/test/pubspec 等） |
| F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore | 同上 | **True**（4,412 B，mtime 2026-09-20） |
| pipocket/app/assets/engine/ 打包脚本 | W3:78「项目原有资产打包脚本」 | **目录存在**，但其中只有资产（24 项：pi.tgz、npm.tgz、lib*.so、manifest/settings/models-store），**没有打包脚本** |
| pipocket/releases/ | W6 交付/复核 | **True**（249 个文件；最新 pipocket-v1.4.4-reviewed-arm64-release.apk 78,463,858 B） |
| pipocket/issues/ | 共用提示词/W1 | **True**（87 个 .md，含 INDEX.md + ISSUE-006..099） |
| pipocket/docs/progress.md | AGENTS/文档 | **True** |
| dart 命令 | W3/W4/W5/W6 验收 | **NOT FOUND**（PATH 无 dart）；F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe **True**（run-logic-tests.ps1 里硬编码的正是它） |
| flutter 命令 | 构建纪律/W6 | **NOT FOUND**（PATH 无 flutter）；F:\flutter-sdk\bin\flutter.bat **True**；F:\flutter\ 为空目录 |
| node | 本地探针 | D:\Programs\nodejs\node.exe |
| pwsh | 全程 | F:\Program Files\PowerShell\7\pwsh.exe |

- **FACT**：run-logic-tests.ps1 第 6 行硬编码 $dart = "F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe"；该文件存在 ⇒ 逻辑测试可跑（58 个 *_test.dart，与 CHANGELOG「logic 58/58」一致）。
- **FACT**：实际资产打包脚本不在 pipocket/tools/（该目录仅 check-engine-libs.dart / check-engine-npm-tgz.dart / run-logic-tests.ps1 / run-runtime-tests.py / verify-release.py）。全仓按名称搜索得到的引擎打包脚本：
  - _scratch/pi130-2026-10-20/tools/assemble.mjs、closure.mjs、smoke130.mjs
  - _scratch/pi-subagents-stage1-2026-10-11/tools/repack_pi_asset.mjs
- **INFERENCE**：计划 W3:78 若不给路径，worker 可能重写打包脚本（风险：与项目既有 6300+ 文件/哈希口径漂移）。建议 W3 输入直接写上述 _scratch/pi130-2026-10-20/tools/*（并以 CHANGELOG.md:99/121 的 pi.tgz 14,712,812 B 哈希 8962943c… 为基线）。反证条件 = 另有未公开/未提交的维护版脚本。
- **FACT（缺设备证据的现状）**：本机无法给「真机证据」——无设备连接记录（CHANGELOG 2026-11-04:8 用的是 AVD；TODO.md:27-29 的设备记录是历史快照）。计划 W3:82「真机安全门满足时验证…否则记录未验证」与 W6:116 的写法已包含降级路径，此点不构成计划错误，但意味着 W3-W6 的「真机证据」在当前环境大概率只能标「未验证」。

---

## 6. 需求来源核对：文档解析/PDF/Office 是否「用户已明确请求」

检索范围与命令（PowerShell Select-String，只读）：

    Select-String -LiteralPath 'TODO.md' -Pattern 'PDF|Office|docx|DOCX|解析|附件|文档'
    Select-String -LiteralPath 'CHANGELOG.md' -Pattern 'PDF|Office|docx|DOCX|文档解析|文档预览|解析器'
    Select-String -LiteralPath 'DECISIONS.md' -Pattern 'PDF|Office|docx|DOCX|文档解析|文档预览|解析器'
    Get-ChildItem -LiteralPath 'pipocket/issues' -Filter '*.md' | Select-String -Pattern 'PDF|Office|docx|DOCX|xlsx|pptx|文档解析|文档预览|解析器'

命中（全部相关行）：

- TODO.md:113：「本机可用**附件一张大文本**或长会话堆上下文来构造」——A3 上下文构造，与文档解析无关。
- TODO.md:706-711：图片附件（prompt.images）真机验证记录——是**图片**，不是 PDF/Office。
- CHANGELOG.md:384：subagents.agentOverrides 解析器**不接受 async**——是配置解析器，与文档格式无关。
- DECISIONS.md：**0 命中**。
- pipocket/issues/INDEX.md:87：「PDF / Office / 压缩包 | ❌ | pi 无解析器，UI 必须明说做不到」。
- pipocket/issues/ISSUE-026.md:150：「PDF / Office / 压缩包等二进制 | ⚠️ pi 没有解析器 | 只能"告知路径 + 让 agent 用 bash 找工具"，设备上基本没有可用工具 → 实际不可用」。
- pipocket/issues/ISSUE-028.md:18,96,120-121：PDF/Office 不支持、UI 必须明说、SAF mime 过滤不传 type 的取舍。
- pipocket/issues/ISSUE-086.md:54：「pi-web-access | extension | **待评（不预装）**：移动端确实缺「网页/PDF 抓取」，但要联网 + 大文件面；需先定「谁来付网络与体积成本」」。

结论：

- **FACT**：TODO/CHANGELOG/DECISIONS/issues 中**没有任何「用户请求文档解析/接入解析器/应用内阅读 PDF/Office」的记录**；现存记录相反——ISSUE-026/028/INDEX 都把「不支持」写成既定边界，ISSUE-086 只把「网页/PDF 抓取」列为**待评**（评估，不是用户需求）。
- **FACT**：因此计划 line 35「用户已要求文档解析」与 line 69「用户已明确请求接入解析器」，按仓库可见证据**无法成立**；计划把这些写成给定前提，违反 AGENTS §5.7（不能把无来源陈述写成事实）。
- **UNKNOWN**：用户是否在本次对话/其他渠道提出过该需求。判定所需证据：用户原话（消息/会话记录）、或 TODO/issue 新增条目、或 Lead 的转述并注明来源。在该证据出现前，W2（line 63-73）与 W5（line 98-108）的范围应标为「候选需求，待用户确认」而不是「已明确请求」。
- 附：计划 §一 line 12 的 ASSUMPTION（首期只读预览、不自动发模型）与 ISSUE-026/028 的「不假装支持」原则方向一致；但「首期要做」本身同样缺用户需求来源。

### 6.1 TODO.md 2026-11-04 条目核对（计划 W0 任务 1）

Select-String 'TODO.md' -Pattern '2026-11-04' 命中行：:9（节标题）、:11（发布闸门通过，版本 1.4.4/253，冻结 defc583…/构建 721544d…）、:13（ACCEPTED_RISK 后续验证）、:49/51（2026-11-03 历史 R04/R05/末帧，2026-11-04 已修复复核）。

- **FACT**：audit §2 :32-41 的 TODO 逐条表正好覆盖 TODO.md:11,13,15,16,17,18,20,49-61，与当前 TODO 内容一致 ⇒ **计划 W0 任务 1 已有现成产出**（见 §2）。
- **FACT**：TODO 中没有「pi 1.5 升级」条目（1.5.0 唯一命中是 TODO.md:513 的「A23 内嵌引擎 pi 1.1.0 升级（v1.3.0/240）」，历史记录，指 1.3.0 换代，不是 1.5.0）。

---

## 7. 计划 §一 的事实错误/过时项清单（逐条）

| # | 计划位置 | 计划原文/含义 | 核对结论 | 正确说法 / 建议 |
|---|---|---|---|---|
| 1 | line 7 | manifest = assetVersion 12 / piVersion 1.3.0；pubspec = 1.4.4+253 | **TRUE**（manifest:1、pubspec:19 实测） | 无需改 |
| 2 | line 8 | attach.dart:7,78 拒绝 PDF、Office | **部分不准**：:78 仅 PDF；Office/压缩包在 :81-84 | 改为 attach.dart:7,78-84（或 :62-86） |
| 3 | line 8 | pubspec 已有 archive 依赖 | **TRUE 但不完整**：archive ^4.3.0 已在产品代码 2 处使用（engine_asset_transaction.dart:64 解 pi.tgz；sessions_page.dart:552-561 导 ZIP） | 补：archive 是**已落地能力**，W2/W5 可复用其 ZIP 解码；当前无 XML/PDF/Office 依赖（pubspec:30-38） |
| 4 | line 9 | 上游 release notes 内容（schema/扩展更新记录/流式/新模型/pi.exec；1.4.0 摘要/codemode/分类器图片/供应商） | **本轮未重复核**（外部上游，audit §9 已覆盖）；不判错 | 保持转引 audit §8/§9；不要另起证据链 |
| 5 | line 10 | 1.5.0 RPC 文档 = stdio JSONL；packages 文档 = 包可含扩展/技能/模板/主题/依赖 | **packages 部分 TRUE**（packages.md:3-5）；RPC 部分与 audit §1:8 一致（rpc.md/rpc-extension-ui.md 两标签间无 diff） | 可补一句「audit 已证 RPC 文档与实现 1.3.0→1.5.0 无差异」避免 W4 重做 |
| 6 | line 11 | UNKNOWN：「实际已安装扩展清单、每个扩展最新版本及兼容性、设备当前版本、1.3.0 到 1.5.0 全量变更和移动端覆盖范围尚未完成核对」 | **两半过时**：清单/最新版本/全量变更已有证据（§3、§2）；兼容性与设备当前版本仍 UNKNOWN（需运行/设备证据） | 改写为：「已装清单与版本见 §3.2；全量变更见 audit 377 矩阵；UNKNOWN = 运行时兼容、设备当前版本、移动端逐包可用性」 |
| 7 | line 12 | ASSUMPTION 首期本地只读预览 PDF/图片/文本/DOCX/XLSX/PPTX | **假设可保留**，但当前仓库**无任何文档解析依赖**（pubspec:30-38），且需求来源未证（§6） | W2 前先补用户需求来源；W2 明确「净新增依赖与体积」 |
| 8 | line 35 / 69 | 「用户已要求文档解析」「用户已明确请求接入解析器」 | **无仓库证据**（§6），不能写成前提 | 标 UNKNOWN/待用户确认；或引用用户原话作为来源 |
| 9 | line 19 / 41-50 | W0 作为阶段 0 待做（基线、上游逐版清单） | **重复**：audit 已产出 720 行/377 项（§2）；且 R1–R4 未落盘（sha256 相同） | 先让 W0-fix 按审查 §3 提示词补正 audit；W3/W4 直接以修正后 audit 为输入；计划中显式引用两份文档 |
| 10 | line 52-61（W1） | 「实际已安装扩展清单……属 UNKNOWN」；只读盘点已安装包来源 | **清单可核对**（§3.2 表格可直接作为 W1 输入）；且移动端已有 packages 通道（§4）与 pi-subagents 真机先例 | W1 输入加：桌面 home 路径、6 包版本表、移动端 pihome 路径、App 内安装通道；W1 验收区分「桌面引擎兼容」与「Android 可加载」 |
| 11 | line 75-84（W3） | 输入「W0 矩阵和项目原有资产打包脚本」；验收含 dart analyze + run-logic-tests.ps1 + 真机 | 矩阵已有；**打包脚本无路径**（§5），dart/flutter 不在 PATH（但绝对路径/脚本可用）；无设备 | 给脚本路径（_scratch/pi130-2026-10-20/tools/*、pi-subagents-stage1…/repack_pi_asset.mjs）；写清 dart 绝对路径；设备证据标「未验证」 |
| 12 | line 87-96（W4） | 固定 1.3.0/1.5.0 RPC 文档逐项对照；在隔离配置加载 W1 扩展 | RPC 文档两标签无 diff（audit §1:8）；W1 扩展含**桌面已装**与**移动端可装**两类，后者在桌面引擎验证不能推出 Android 可用 | W4 输入引用 audit P-R 结论；验收分「桌面 1.5.0 加载」与「Android 加载」两栏 |
| 13 | line 122-127（§五） | UNKNOWN：第三方扩展升级目标/Office 解析器未选定；FACT：本计划只核对官方来源和部分仓库文件 | 后句 **TRUE**（计划未引用 audit）；前句「升级目标未定」部分过时（桌面六包 latest=已装，见 §3.2） | 补：桌面扩展无需升级（均 latest）；W1 目标 = 1.5.0 兼容性结论而非版本升级 |

### 7.1 「已可核对却仍写 UNKNOWN」的项（计划中最明确的 4 条）

1. **实际已安装扩展清单**（line 11）→ 可读 C:\Users\12648\.pi\agent\settings.json:2-9 + npm/package.json:4-11 + node_modules 版本（§3.2）。
2. **每个扩展最新版本**（line 11）→ npm registry latest = 已装版本 6/6（§3.2）。
3. **1.3.0 到 1.5.0 全量变更**（line 11）→ audit §9 377 行矩阵（§2）。
4. **TODO 2026-11-04 最新项**（计划 W0 任务 1，line 45）→ audit §2:32-41 已完成逐条核对（§6.1）。

仍应保留 UNKNOWN 的：运行时兼容性（各扩展 × 1.5.0 × Android）、设备当前版本、移动端逐包可用性、用户文档解析需求。判据见各节。

---

## 8. 对计划最小改动的建议（意见，不是事实）

1. W0 改为「补正 audit 的 R1–R4 并回扫」（直接复用审查 §3 的 10 步提示词），不再重做基线/矩阵；计划开头引用两份现存文档并注明 audit sha256。
2. W1 输入换成可执行清单：桌面 pi home 路径 + 6 包版本 + peer/引擎约束 + 移动端 pihome 与 App 内安装通道；验收拆「桌面 1.5.0 兼容」/「Android 可加载」两栏。
3. W2/W5 前补「用户需求来源」；并把 archive 已在用、当前无解析依赖、APK 体积基线（pi.tgz 14.7 MB / npm.tgz 3.39 MB）写进选型约束。
4. W3 写明打包脚本实际路径与基线哈希（pi.tgz 8962943c…2b17，14,712,812 B，assetVersion 12）。
5. 所有 dart analyze 命令注明需要 PATH 或绝对路径 F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe；构建镜像/keystore 已存在但设备未接。

---

## 9. UNKNOWN（本核查仍无法判定）与需 Lead 定夺

1. **UNKNOWN**：audit R1–R4 补正由谁落盘（审查 §3 已给提示词）。判据：audit sha256 是否变化 + §2 四项回应表。
2. **UNKNOWN**：用户是否真的要求过「文档解析/应用内阅读」。缺证据：用户原话或新 issue；现有仓库记录相反（§6）。
3. **UNKNOWN**：桌面六扩展在 pi 1.5.0 桌面运行时的实际兼容（需在隔离 PI_CODING_AGENT_DIR 下加载并记录日志；本轮未运行，只做静态依赖检查）。
4. **UNKNOWN**：移动端设备当前版本/已装扩展（需设备 dumpsys / pm path；本轮禁触设备）。
5. **UNKNOWN**：pi-lens 在 Android 是否完全不可加载（依据是 @ast-grep/napi 无 android 平台包 + ISSUE-086 结论；缺 Android 实测日志）。判据：真机装 npm:pi-lens 看引擎日志/扩展加载错误。
6. **需 Lead 定夺**：是否接受「W0 已完成、只需补正」的路线（可省大量重复工作）；是否要求计划显式引用两份现存文档；是否要求把「用户文档解析需求」补来源后再排 W2/W5。
7. **需 Lead 定夺**：验收门槛在无设备环境的降级口径（W3/W6 的「真机证据」只能记未验证，是否阻塞交付）。

---

## 附：本轮执行的主要只读命令（可复现）

    Get-Content pipocket/app/assets/engine/engine_manifest.json
    Get-Content pipocket/app/pubspec.yaml（含 :19、:38）
    Get-Content pipocket/app/lib/attach.dart（1-100 行）
    Select-String -Path pipocket 全仓 -Pattern 'package:archive'
    Get-FileHash -Algorithm SHA256 docs/pi-1.3-to-1.5-audit-2026-11-04.md
    Select-String '^#{1,4} ' docs/pi-1.3-to-1.5-audit-2026-11-04.md
    Select-String '^| (coding-agent|ai|...)-[0-9]+' docs/pi-1.3-to-1.5-audit-2026-11-04.md  → 377
    Get-Content C:\Users\12648\.pi\agent\settings.json
    Get-Content C:\Users\12648\.pi\agent\npm\package.json
    Get-Content C:\Users\12648\.pi\agent\npm\node_modules\<6 包>\package.json
    Get-Content F:\Pi\package.json；F:\Pi\package-lock.json（ConvertFrom-Json -AsHashtable）
    Get-Content F:\Pi\node_modules\@earendil-works\pi-coding-agent\package.json
    Get-Command pi；Get-Content F:\Pi\pi.ps1
    Invoke-RestMethod https://registry.npmjs.org/<6 包>   （latest/license）
    Invoke-RestMethod https://registry.npmjs.org/@ast-grep%2fnapi   （optionalDependencies）
    Get-Content pipocket/app/lib/engine_service.dart（540-692、900-1040 段）
    Get-Content pipocket/app/lib/engine_setup.dart（40-170、195-270 段）
    Get-Content pipocket/app/lib/settings_manager.dart（40-210 段）
    Get-Content pipocket/app/lib/settings_page.dart（430-554、950-1130 段）
    Get-Content pipocket/app/lib/resource_catalog.dart（1-130 段）
    Get-ChildItem/Select-String pipocket/issues/*.md（PDF/Office/解析）
    Select-String TODO.md / CHANGELOG.md / DECISIONS.md（2026-11-04、1.5.0、PDF/Office/解析）
    Test-Path（§5 全部路径）；Get-Command dart/flutter/node/pwsh

未执行（按约束）：dart analyze、构建、设备操作、包安装/升级、模型调用、修改任何被核查文件。

---

## 补充：audit 并发修订追踪（时效更正，2026-11-04 17:32 +08:00）

**背景**：本报告 §2.1 完成于约 17:20-17:22，当时 docs/pi-1.3-to-1.5-audit-2026-11-04.md 的 sha256 = **93C0565EEB638F06BEB011E15C56B6A45C7FDC0A1342DC0466E0A433A3EA7E80**（407,893 B，720 行），与审查文档 :5 声明的被审版本逐字节相同 ⇒ 当时「R1–R4 尚未落盘」成立。

**FACT（并发进程修订观测，Lead 提供时间线 + 本轮独立复核）**：该文件在审查期间被另一个并发进程连续改动：

| 时间 | 大小 | sha256 | 证据 |
|---|---|---|---|
| 17:15 前 | 407,893 B | 93C0565E…（raw） | 与本轮 §2.1 读取、审查 :5 声明一致 |
| 17:25:04 | 421,073 B | 300F20CD…（raw，Lead 观测） | line 3 已写「本次仅按 R1–R4 修订本报告」；line 774 出现「## 12. R1–R4补正回应（2026-11-04）」；line 138 出现「### 6a. R1–R4 补正：实际消费者与触发操作」 |
| 17:27:25 | 423,218 B | **E6CE837B0711FCFEC33900E3FD3C3B8F49E0CC784444873DAC3B5099A1C0CA4A**（raw，本轮 17:32:29 复测） | 801 行；§6a（138-211）、§12（774-800）落盘 |

**FACT（本轮 17:32:29 独立复测）**：

    MEASURE_TIME=2026-11-04 17:32:29 +08:00
    AUDIT_SIZE=423218 ; AUDIT_MTIME=2026-11-04 17:27:25 ; AUDIT_LINES=801
    AUDIT_SHA256=E6CE837B0711FCFEC33900E3FD3C3B8F49E0CC784444873DAC3B5099A1C0CA4A
    PLAN_SHA256=EFFC70E70B91C9A87701406E3DC51E59EAA98054161357FC5C85944FB6AF7FF9（未变）
    REVIEW_SHA256=888BB34A7E7DF99B9082E32F72B96807B0395E522CE666BAD16E968275D4F803（未变）

- **FACT（更正）**：截至 17:32:29，「R1–R4 未落盘」**已不成立**：新版本自述「本次仅按 R1–R4 修订本报告」（line 3），并新增 §6a 与 §12；§12:776 自记「修订前报告 sha256 为 93c0565e…，与独立审查记录一致」，§12:780-783 逐条回应 R1–R4（均为「接受」+ 已回读/已改），§12:795 记录覆盖检查 CHECK_OK（source_rows=377 unique=377 unchanged_source_columns=377 R1_R4=passed）。
- **FACT（仍在变动风险）**：该文件在 17:15→17:27 间至少出现 3 个大小/哈希状态；本轮 17:32 之后未再复测其稳定性。**计划若派发 W0/W4/W6，必须绑定明确 sha256 + 行数**，否则 worker 之间可能出现「引用旧行号/旧结论」的漂移（例如本报告 §2.2/§3 引用的 audit 行号均基于 93C0565E… 的 720 行版本；新版本因 +81 行，§7/§8/§9/§10 行号整体后移约 51 行）。
- **FACT（新旧章节锚点对照）**：新版本标题行号：§1=5、§2=15、§3=45、§4=53、§5=81、§6=114、§6a=138、§7=212、§8=223、§9=274、§10=731、§11=745、§12=774；矩阵行数仍 = **377**（本轮复测）。
- **INFERENCE**：本报告其余结论不因该修订失效：W0 已由 audit 完成（现更进一步：R1–R4 已补正）；桌面扩展清单/版本、移动端 npm 扩展通道、文档解析需求无据、打包脚本位置等均为独立于 audit 版本的本地事实。反证条件：新版 §6a/§12 若推翻上述本地事实（本轮抽查未见）。
- **建议**：计划/交接文档写成「audit@<sha256>（<行数>）」；Lead 收工前再做一次 Get-FileHash + mtime 复读，确认修订进程已停止（mtime 不再前进）。
