# W2 操作证据记录

FACT：以下按本轮工具实际结果记录；未捕获的原始流不伪造为日志文件。输入版本见 root-head.txt、pipocket-head.txt、input-hashes.jsonl；之后读取以 inputs 固定副本为准。本目录外没有任务交付写入。未提交 git。

| 步骤 | 操作/命令 | 退出结果 | 证据与性质 |
|---|---|---|---|
| 1 | Get-Content AGENTS.md / PROJECT.md / TODO.md；rg 文件/附件实现；读取派发 v3 | 首批组合命令 0，输出截断；随后定向补读 | inputs 中规则/派发文件；源码研究，不是运行 |
| 2 | Get-Content attach.dart；chat_page 1120..1265 / 2022..2065；rg issues | 0；错误路径 build.gradle* 在 PowerShell 下报无效路径 | inputs；后续指定 build.gradle.kts 回查 |
| 3 | flutter --version；错误包路径 MainActivity.kt | 1：flutter 不在 PATH；MainActivity 路径不存在 | 随后 rg --files 定位 com/pipocket/pipocket；未冒称运行成功 |
| 4 | git rev-parse HEAD；git status --porcelain=v1；pipocket 同命令；Copy-Item；Get-FileHash | 组合命令 0；git 提示无法读取用户全局 ignore（Permission denied） | 两仓 *-head/status.txt；input-hashes.jsonl；不是干净仓假设 |
| 5 | web open/search 官方 Android、pub.dev、Syncfusion、Microsoft | 页面成功；pub.dev API 和两个 license URL 返回 Internal Error，无进程退出码 | W2-DOCS 中来源；失败 URL 不当能力依据 |
| 6 | F:/flutter-sdk/bin/flutter.bat --version | 长时间无输出，主动 Ctrl-C，退出 1 | flutter-version.txt 空；缓存文件 flutter-cache-version.json 仅静态证据 |
| 7 | Invoke-WebRequest pub.dev/api/packages/包/versions/版本 | 沙箱网络四次拒绝套接字；捕获错误后组合退出 0 | fetch-errors.txt 保留真实错误；0 不代表请求成功 |
| 8 | 相同四个公开元数据 URL，经工具允许的网络权限重试 | 0，四份 JSON 成功 | *-metadata.json，精确直接依赖与官方归档哈希 |
| 9 | Invoke-WebRequest archive_url → 系统 TEMP；Get-FileHash；tar -xOf LICENSE；Remove-Item 指定临时文件 | 0，四哈希相同 | package-hashes.txt、*-LICENSE.txt；临时归档删除。未运行包代码 |
| 10 | 读取 SafePickedFile.kt / ui/chat.dart；复制到本任务 inputs | 0；先前错误 wildcard image 搜索退出1，后续 rg lib -g '*.dart' 成功定位 | inputs/SafePickedFile.kt、inputs/ui-chat.dart |
| 11 | apply_patch 新建 W2-DOCS / 本记录；内容与清单复核 | 工具成功 | 仅研究交付；没有 App analyze/test/build/device/model PASS |

UNKNOWN：本轮未从最早的终端命令保存完整逐行 stdout，只有工具历史和上述定向输入快照。若审计要求完整会话原始流，需由宿主导出聊天工具记录，不用重跑结果冒充原始记录。

FACT：工作区含其他任务更改；本任务只新增 W2。收尾未修改全局记忆、共享 TODO/CHANGELOG 或只读功能书；未要求用户密钥。
