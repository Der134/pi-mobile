# DS-R-04 独立审核报告：DS5 阶段A（批次 4，2026-11-06）

**结论（建议，非批准）**：DS5 阶段A 可按其声明范围接受。我在最终交付字节上复核了输入身份、DS4 窄增量、asset17 组合、预检 APK、宿主条目、恢复骨架、清理与无设备/无网络边界，未发现 P0/P1/P2；发现 4 项 P3 与若干 INFO/NOTE。该交付不是发布通过包、不是最终 SKU、不是 DS6 最终包；DS2 未合并/未冻结符合依赖门。

**FACT｜交付身份**：DS5-after-lead16 目录 193 文件（191 受清单 + SHA256.json + DELIVERY-VALIDATION.json 两个声明排除）；清单 sha256=aa875c83e739c35a00baaaf701955b1df32d8358739eb5bd31e50deaa4c7c4f2。我两遍全量读取 191/191 行 sha256/bytes 全匹配、0 缺失、0 未列（除 2 个声明排除），列明字节合计 213,414,786。

**FACT｜输入身份**：派发包 66/66 匹配、manifest sha=d5ef96b9…；FINAL16 source zip=7deca59b…/427,334,154 B/622 成员；内嵌 pi.tgz=0b38ddf1…、npm.tgz=cb7359b4…、manifest=31dfc95e…(16/1.5.0)；旧 debug APK=59617510…；DS4 run2 bundle ZIP=ddbd6a22…/2,197,399 B/82 成员 (testzip OK)；DS4 两补丁=4fc5d6dc…/631391a7…；DS1 receipt entry=7923a87f…；官方 pi 源归档=1015146c…/10,425,575 B；官方构建三入口=14eb4c83…/8417cf2d…/1876b689…；release APK=ca0176ef…/78,463,858 B；keystore=03d10758…（4,412 B）、key.properties=f6a2e18a…（149 B，仅哈希）。以上全部与交付声明一致。

**FACT｜DS4 窄增量（独立复核）**：DS4 runtime ZIP 我解包核对 82/82 成员；asset17 内 dist/bundle 82 成员与 DS4 ZIP 逐字节相同（82/82 common、0 mismatch）。运行时两模块在 APK/asset17 中的实际哈希=DS4 after-images（validation.js=2e7eac3b…、tool-definition-wrapper.js=683c063d…）。source patch 我在 sealed pi-official.tgz 上独立 check/apply=0，4 个 after-image 哈希（29c0c7b6…、27a097f4…、a478e9d8…、3f87a1dd…）与 DS4-SOURCE-PATCH 记录完全一致。43 schema 输入与 4 本地模块在 asset17 相对 asset16 无差异（我的成员级 diff 中除 6 改动/5+5 bundle chunk 交换/provenance 外无变化）。

**FACT｜asset17 组合（独立复算）**：after-images/pi-asset17-provisional.tgz=74b423ee…/15,064,769 B/6,422 成员/0 目录，与 source pi.tgz 逐成员 diff：改动 6（3 bundle + 2 runtime 模块 + provenance）、新增 5 bundle chunk、删除 5 旧 chunk，其余 6,411 成员与 asset16 相同（含 43 schema 与 4 本地模块）；engine_manifest=assetVersion 17/piVersion 1.5.0（9e9e4916…/43 B）；provenance=2f9405c3…/2,558 B。npm.tgz 17,286 entries=15,529 files+1,757 dirs，与 PI-V2-FINAL-MEMBERS/NPM-V2-MEMBERS 证据计数一致。

**FACT｜预检 APK（独立复核）**：artifacts/pipocket-engine17-ds5precheck-debug.apk=11a781ea…/192,886,441 B/644 成员/testzip OK；aapt2：package com.pipocket.pipoc.ds5precheck.debug、vc253、versionName 1.4.4-debug、min24/target36、native-code arm64-v8a；apksigner：1 个 v2 signer、CN=Android Debug、cert SHA-256=b6cde0ba…；APK 内 pi.tgz=74b423ee(asset17)、npm.tgz=cb7359b4、manifest=9e9e4916(17)、lens-assets.tgz=de3ce946…（与 FINAL16 相同，未并入 DS2 lens v4）、lens-manifest=7ce8cf6a…。

**FACT｜宿主条目（我独立执行）**：从 APK 内 pi.tgz 解 6,422 文件后，node dist/bundle/cli.js --version => exit 0 stdout 1.5.0；--help => exit 0 真实 pi 用法；package.json=@earendil-works/pi-coding-agent 1.5.0；从 APK 内 npm.tgz 解 npm 核心后 node npm/bin/npm-cli.js --version => exit 0 stdout 11.19.0；六个扩展 package.json 版本=2.15.0/2.15.0/4.4.8/0.22.0/0.84.0/0.46.0，与交付证据一致。每次在隔离 HOME/TEMP 下执行，无网络/模型请求。

**FACT｜恢复骨架/环境/清理**：release APK 我核=ca0176ef…、com.pipocket.pipoc、vc253、versionName 1.4.4、cert 450abf95…；keystore/key.properties 与交付哈希一致（我只做只读哈希）；CLEANUP 记录 native rd /s /q 精确路径，pre 56,553 文件/8,404 dirs/3,893,788,961 B，postAbsent+re-read TRUE；当前该 D 根不存在（我复读）。OPERATIONS 69 条，无 adb/设备命令、无网络命令；交付无私有密钥/keystore/key.properties 拷贝（扫描 0），无真实凭证（sk- 命中均为 rpiv-ask/disk-cleanup 等假阳性）。

## 发现

- **DS5-P3-01｜交付文件数口径**：REPORT/用户摘要写“交付 191 文件/约213MB”，实际目录 193 文件（191 受清单 + SHA256.json + DELIVERY-VALIDATION.json 两个声明排除）。DELIVERY-VALIDATION 的 fileCount=191 与 scope 已声明排除，但建议统一写“191 受清单 + 2 声明排除（共 193）”。
- **DS5-P3-02｜source manifest tree hash 的配方不足以独立复算**：INPUTS-VERIFY 记录规则“sorted lines 'relpath<TAB>sha256<TAB>bytes<TAB>octal-mode'；sha256 of UTF-8 text”与结果 e9d63fc9…；我按该规则对 sealed ZIP 622 成员复算得 ef4437da…，不一致。最可能原因是 octal-mode 的来源/格式（ZIP external_attr vs 解包后 Windows 磁盘 mode）以及行尾/末尾换行未写明。建议记录 mode 的精确来源、格式（如 0755 vs 755）、行分隔与末尾换行，并附一个可执行复算脚本；或改用逐文件 manifest。关闭判据：按文档配方一次复现 e9d63fc9…。
- **DS5-P3-03｜若干核心断言为证据回读、未在交付内独立重跑**：official build（exit0、0.636 s、Built 82 files）与 repack baseline reproduction（b1d98f42 + 01df7560 → 0b38ddf1）只在 DS5 证据中回读；我未重跑这两个构建/打包实验（输入在 F: 固定归档中且 INPUTS 已登记 b1d98f42/01df7560/NPM-V2-MEMBERS 引用；asset17 输出组合与 bundle 对比已被我独立复核）。RERUN.md 应标注“这两项需 F: 指定固定输入路径”，避免读者以为 delivery 自包含可跑。
- **DS5-P3-04｜key.properties 措辞**：REPORT 说“app key.properties present read-only（content not read）”，但实际计算了 SHA-256（读数不可避免）；建议改为“仅哈希，未解析/未打印/未拷贝”，并保留交付无密钥材料的事实。
- **NOTE-01｜npm 分区计数差异（DS5 已披露）**：我复算 extension subtree=13,580 files+1,298 dirs（14,878 entries），rest=1,949 files+459 dirs（2,408 entries），总 17,286，与 DS5 记录一致；leader 参考 2,406+14,879 是分区标签差异，不影响字节。
- **NOTE-02｜asset17 的 assetVersion=17 为临时值**：交付已多处标注 provisional；最终冻结必须由 leader 分配，且不得对同一编号使用不同字节。DS6/DS5 不得把预检 APK 或 asset17 当最终 SKU。
- **NOTE-03｜模型/能力记录为自述**：DS5 记录 visibleModelId=deepseek-flash（harness runtime statement），thinking=UNKNOWN，imageViewing 未使用（Phase A 无截图）。本轮我未独立确认模型身份。
- **NOTE-04｜DS2 依赖门正确暂停**：DS2-R4 未合并/未冻结；O-01/O-02 列出未来 receipt 文件与冲突点；我核对 asset17/APK 内 lens-assets.tgz 仍为 FINAL16 de3ce946…（非 DS2 lens v4 6e8572ae…），delivery patches 只有收到的 DS4 补丁，无 DS2 合并痕迹。

## 分层结论

| 层 | 结论 |
|---|---|
| 交付完整性（191 行双读/193 文件/排除项） | PASS |
| 固定输入与 DS4 窄增量（ZIP 82/82、patch 后像、asset17 组合） | PASS（独立复算） |
| 预检 APK（哈希/ZIP/badging/签名/ABI/内资产） | PASS（独立 aapt2/apksigner/zip 复核） |
| APK 内真实 CLI 与 npm 宿主条目 | PASS（我独立运行：pi 1.5.0、npm 11.19.0、六扩展版本一致） |
| 恢复骨架/正式身份只读事实 | PASS（release hash/vc/cert 复核；未执行设备） |
| repack baseline reproduction / official build | 证据已读、未独立重跑（输入在 F: 固定归档；asset17 输出与 bundle 已独立复核） |
| 设备/正式恢复/DS2 最终冻结 | UNKNOWN，交付明确未做且列 O-01/O-02/O-06/O-07 |

## 给 leader 的建议动作

1. 接受本交付为 DS5 阶段A 的 host 准备证据（不是最终包）；DS5 仍需等 DS2 正式接收+leader 冻结后才做最终组合/构建/恢复配对。
2. 建议让 DS5 在下一次窄修订中修 P3-01/02/03/04（文件数口径、source manifest tree hash 配方、RERUN 输入路径声明、key.properties 措辞）；其余为 NOTE，不改字节。
3. 最终 assetVersion/versionCode/证书 SKU 由 leader 分配并写进冻结清单；预检 APK（com.pipocket.pipoc.ds5precheck.debug）与 asset17 不得用于 DS6 阶段B。

## 边界声明

本报告是审核建议；最终接收/范围由用户与 leader 决定。我未修改产品/DS5 交付/共享源码/keystore；未发 ADB、未操作设备、未安装包、未调用模型/网络；凭证只做分类扫描，未输出密钥内容。所有探针在我的 D 根执行，归档后按精确路径删除并复读不存在。
